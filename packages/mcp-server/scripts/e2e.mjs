#!/usr/bin/env node
// End-to-end check of a packed tarball over real MCP stdio:
//   node scripts/e2e.mjs <path-to-itsdonebro.tgz> <footage-dir> [--transcribe]
// Connects like an agent would (npx), lets the engine auto-install, then
// creates a project, imports and analyzes footage, and reads the summary.
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const [tgz, footage] = process.argv.slice(2).map((p) => resolve(p));
const transcribe = process.argv.includes("--transcribe");
if (!tgz || !footage) {
  console.error("usage: e2e.mjs <tgz> <footage-dir> [--transcribe]");
  process.exit(2);
}

const t0 = Date.now();
const client = new Client({ name: "itsdonebro-e2e", version: "0" });
await client.connect(new StdioClientTransport({
  command: process.platform === "win32" ? "npx.cmd" : "npx",
  args: ["-y", `--package=${tgz}`, "itsdonebro"],
  stderr: "inherit",
  env: { ...process.env }, // the SDK forwards only a safe subset by default
}));
const { tools } = await client.listTools();
console.log(`connected in ${Date.now() - t0} ms — ${tools.length} tools`);
if (!client.getInstructions()) throw new Error("server sent no instructions");

let failed = false;
async function call(name, args, { expectError = false } = {}) {
  const t = Date.now();
  const r = await client.callTool({ name, arguments: args }, undefined, { timeout: 20 * 60_000 });
  const text = r.content.map((c) => c.text ?? "").join("");
  const ok = expectError ? r.isError : !r.isError;
  if (!ok) failed = true;
  console.log(`${ok ? "PASS" : "FAIL"} ${name} (${Date.now() - t} ms) ${text.replace(/\s+/g, " ").slice(0, 240)}`);
  return text;
}

await call("doctor", {});
const workdir = mkdtempSync(join(tmpdir(), "idb-e2e-"));
const manifest = JSON.parse(await call("create_project", { name: "e2e", source_dir: footage, workdir }));
const project_dir = manifest.project_dir;
await call("import_media", { project_dir });
await call("analyze_media", { project_dir, no_transcribe: !transcribe, model: "tiny" });
const summary = JSON.parse(await call("get_project_summary", { project_dir }));
if (!(summary.video_count >= 1)) { failed = true; console.log("FAIL summary has no clips"); }
await call("get_project", { project_dir: join(workdir, "does-not-exist") }, { expectError: true });

const usage = JSON.parse(await call("get_token_usage", { project_dir }));
console.log(`token usage: ~${usage.total_tokens} tokens over ${usage.calls} calls (top: ${usage.by_tool.slice(0, 3).map((t) => `${t.tool} ${t.total}`).join(", ")})`);

await client.close();
console.log(failed ? "e2e FAILED" : `e2e passed in ${Math.round((Date.now() - t0) / 1000)} s`);
process.exit(failed ? 1 : 0);
