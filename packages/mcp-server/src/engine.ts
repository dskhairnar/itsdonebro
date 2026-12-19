import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { existsSync, realpathSync } from "node:fs";
import { dirname, isAbsolute, relative, resolve } from "node:path";
import { ensureEngine, type Extra } from "./bootstrap.js";

const execFileP = promisify(execFile);

const ALLOWED = new Set([
  "create-project", "get-project", "inspect-media", "thumbnails",
  "transcribe", "read-transcript", "review", "storyboard", "cut",
  "analyze", "summary", "clip-details", "transcript-excerpt",
  "render", "render-status", "music-list", "music-fetch", "music-bed",
  "validate-export", "make-card",
]);

/**
 * The only way out to the local editing engine: a fixed `<engine> <cmd>`
 * subprocess. No arbitrary shell, no user-supplied command strings.
 * The binary is the managed engine (auto-installed on first use) unless
 * ITSDONEBRO_ENGINE_BIN points elsewhere.
 */
export async function frameflow(args: string[], extras: Extra[] = []): Promise<unknown> {
  if (!args.length || !ALLOWED.has(args[0])) {
    throw new Error(`refused engine command: ${args[0] ?? "(empty)"}`);
  }
  const bin = await ensureEngine(extras);
  let stdout: string, stderr: string;
  try {
    ({ stdout, stderr } = await execFileP(bin, args, {
      maxBuffer: 32 * 1024 * 1024,
      timeout: 60 * 60 * 1000, // renders can be long
    }));
  } catch (e) {
    throw new Error(engineError(args[0], e as EngineFailure));
  }
  if (!stdout.trim()) throw new Error(`engine ${args[0]} produced no output. ${lastLine(stderr)}`);
  try {
    return JSON.parse(stdout);
  } catch {
    return { raw: stdout, stderr };
  }
}

interface EngineFailure { stderr?: string; stdout?: string; code?: number | string; killed?: boolean; signal?: string; message: string }

const lastLine = (s = "") => s.trim().split(/\r?\n/).filter(Boolean).pop() ?? "";

/**
 * Turn a failed engine run into something an agent can act on: the final
 * error line (e.g. `FileNotFoundError: …`) first, a short stderr tail for
 * context — never a 2 KB Python traceback as the headline.
 */
export function engineError(cmd: string, e: EngineFailure): string {
  if (e.killed || e.signal) return `engine ${cmd} was stopped (${e.signal ?? "timeout"}).`;
  if (e.code === "ENOENT") return `engine binary not found. Run the doctor tool for a fix.`;
  const stderr = (e.stderr ?? "").trim();
  const headline = lastLine(stderr) || lastLine(e.stdout) || e.message;
  const tail = stderr.split(/\r?\n/).slice(-8, -1).join("\n");
  return [`engine ${cmd} failed: ${headline}`, tail && `\n--- engine log (tail) ---\n${tail}`]
    .filter(Boolean).join("");
}

/** realpath of `p`, or of its nearest existing ancestor + the rest. */
function realish(p: string): string {
  let cur = p;
  const rest: string[] = [];
  while (!existsSync(cur)) {
    const up = dirname(cur);
    if (up === cur) return p;
    rest.unshift(cur.slice(up.length).replace(/^[\\/]+/, ""));
    cur = up;
  }
  return resolve(realpathSync.native(cur), ...rest);
}

/**
 * Confine file paths the agent passes to the project dir. Any resolved path
 * must stay inside it — also after following symlinks, so a link planted in
 * the project can't redirect writes elsewhere. Original footage dirs are
 * referenced, never written.
 */
export function insideProject(projectDir: string, ...parts: string[]): string {
  const base = resolve(projectDir);
  const p = resolve(base, ...parts);
  const within = (root: string, target: string) => {
    const rel = relative(root, target);
    return rel !== "" && !rel.startsWith("..") && !isAbsolute(rel);
  };
  if (!within(base, p)) throw new Error(`path escapes project dir: ${p}`);
  if (!within(realish(base), realish(p))) {
    throw new Error(`path escapes project dir via symlink: ${p}`);
  }
  return p;
}
