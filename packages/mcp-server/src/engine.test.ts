import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { engineError, insideProject } from "./engine.js";

const proj = () => {
  const root = mkdtempSync(join(tmpdir(), "idb-"));
  const p = join(root, "proj");
  mkdirSync(join(p, "assets"), { recursive: true });
  return { root, p };
};

test("allows paths inside the project, existing or not", () => {
  const { p } = proj();
  assert.equal(insideProject(p, "assets", "music", "bed.m4a"), join(p, "assets", "music", "bed.m4a"));
  assert.equal(insideProject(p, "assets/../exports/x.mp4"), join(p, "exports", "x.mp4"));
});

test("rejects traversal, absolute paths and the project root itself", () => {
  const { p } = proj();
  assert.throws(() => insideProject(p, "../outside.txt"), /escapes/);
  assert.throws(() => insideProject(p, "assets", "../../x"), /escapes/);
  assert.throws(() => insideProject(p, "/etc/passwd"), /escapes/);
  assert.throws(() => insideProject(p, "."), /escapes/);
  assert.throws(() => insideProject(p + "-sibling", "..", "proj-sibling-evil"), /escapes/);
});

test("rejects a prefix-sibling directory", () => {
  const { root, p } = proj();
  mkdirSync(p + "2");
  assert.throws(() => insideProject(p, "..", "proj2", "f"), /escapes/);
  void root;
});

test("rejects paths that leave the project through a symlink", { skip: process.platform === "win32" }, () => {
  const { root, p } = proj();
  const outside = join(root, "outside");
  mkdirSync(outside);
  symlinkSync(outside, join(p, "assets", "link"));
  assert.throws(() => insideProject(p, "assets", "link", "new.wav"), /symlink/);
  writeFileSync(join(outside, "f"), "");
  symlinkSync(join(outside, "f"), join(p, "filelink"));
  assert.throws(() => insideProject(p, "filelink"), /symlink/);
});

test("allows a symlinked project dir whose contents stay inside", { skip: process.platform === "win32" }, () => {
  const { root, p } = proj();
  const alias = join(root, "alias");
  symlinkSync(p, alias);
  assert.equal(insideProject(alias, "assets", "x"), join(alias, "assets", "x"));
});

test("engineError surfaces the final traceback line", () => {
  const stderr = 'Traceback (most recent call last):\n  File "x", line 1\nFileNotFoundError: no such project: /tmp/p\n';
  const msg = engineError("summary", { message: "Command failed", stderr, code: 1 });
  assert.match(msg, /^engine summary failed: FileNotFoundError: no such project/);
  assert.match(engineError("x", { message: "", code: "ENOENT" }), /doctor/);
});

test("usage meter aggregates per tool and persists per project", async () => {
  const { recordUsage, usageReport } = await import("./usage.js");
  const { p } = proj();
  mkdirSync(join(p, "logs"));
  recordUsage("get_project_summary", { project_dir: p }, "x".repeat(400));
  recordUsage("get_clip_details", { project_dir: p }, "x".repeat(40));
  recordUsage("doctor", {}, "x".repeat(8));
  const r = usageReport(p);
  assert.equal(r.calls, 2);
  assert.equal(r.by_tool[0].tool, "get_project_summary");
  assert.equal(r.out_tokens, 110);
  assert.equal(usageReport().calls, 3);
});

test("jsonArg saves inline JSON in the project and passes paths through", async () => {
  const { jsonArg } = await import("./jsonarg.js");
  const { readFileSync } = await import("node:fs");
  const { p } = proj();
  const dest = jsonArg(p, ' {"blocks": []}', "edit_plan.json");
  assert.equal(dest, join(p, "edit_plan.json"));
  assert.deepEqual(JSON.parse(readFileSync(dest, "utf8")), { blocks: [] });
  assert.equal(jsonArg(p, "/some/plan.json", "edit_plan.json"), "/some/plan.json");
  assert.throws(() => jsonArg(p, "{bad", "edit_plan.json"), /invalid/);
});
