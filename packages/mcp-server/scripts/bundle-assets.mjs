// Copies the Python engine and the video-editor skill into this package so
// the published tarball is self-contained (no git clone, no PyPI).
import { cpSync, rmSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const pkg = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const repo = resolve(pkg, "../..");
const skip = (p) => !/(__pycache__|\.venv|\.pytest_cache|\.egg-info|\.pyc$)/.test(p);

for (const [from, to] of [
  ["engine/python/pyproject.toml", "engine/pyproject.toml"],
  ["engine/python/src", "engine/src"],
  ["packages/skill/video-editor", "skill"],
  ["LICENSE", "LICENSE"],
  ["NOTICE", "NOTICE"],
]) {
  rmSync(resolve(pkg, to), { recursive: true, force: true });
  cpSync(resolve(repo, from), resolve(pkg, to), { recursive: true, filter: skip });
  console.log(`bundled ${from} -> ${to}`);
}
