import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { resolve, sep } from "node:path";
import { ensureEngine, type Extra } from "./bootstrap.js";

const execFileP = promisify(execFile);

/**
 * The only way out to the local editing engine: a fixed `frameflow <cmd>`
 * subprocess. No arbitrary shell, no user-supplied command strings.
 * The binary is the managed engine (auto-installed on first use) unless
 * FRAMEFLOW_BIN points elsewhere.
 */
export async function frameflow(args: string[], extras: Extra[] = []): Promise<unknown> {
  // Defensive: subcommand must be one of the known-safe verbs.
  const ALLOWED = new Set([
    "create-project", "get-project", "inspect-media", "thumbnails",
    "transcribe", "read-transcript", "review", "storyboard", "cut",
    "analyze", "summary", "clip-details", "transcript-excerpt",
    "render", "render-status", "music-list", "music-fetch", "music-bed",
    "validate-export", "make-card",
  ]);
  if (!args.length || !ALLOWED.has(args[0])) {
    throw new Error(`refused frameflow args: ${args[0] ?? "(empty)"}`);
  }
  const bin = await ensureEngine(extras);
  const { stdout, stderr } = await execFileP(bin, args, {
    maxBuffer: 32 * 1024 * 1024,
    timeout: 60 * 60 * 1000, // renders can be long
  });
  if (!stdout.trim()) throw new Error(`frameflow produced no output. stderr: ${stderr}`);
  try {
    return JSON.parse(stdout);
  } catch {
    return { raw: stdout, stderr };
  }
}

/**
 * Confine file paths the agent passes to the project dir. Any resolved path
 * must stay inside it — original footage dirs are referenced, never written.
 */
export function insideProject(projectDir: string, ...parts: string[]): string {
  const base = resolve(projectDir);
  const p = resolve(base, ...parts);
  if (!p.startsWith(base + sep)) {
    throw new Error(`path escapes project dir: ${p}`);
  }
  return p;
}
