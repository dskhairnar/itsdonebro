import { mkdirSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { insideProject } from "./engine.js";

/**
 * Tools that take a JSON file also accept the JSON inline: agents often
 * pass it directly, and a failed call plus a retry costs more tokens than
 * writing the file here. Inline JSON is validated and saved inside the
 * project; anything else is treated as a path.
 */
export function jsonArg(projectDir: string, value: string, fileName: string): string {
  const v = value.trim();
  if (!v.startsWith("{") && !v.startsWith("[")) return value;
  let parsed: unknown;
  try {
    parsed = JSON.parse(v);
  } catch (e) {
    throw new Error(`inline JSON for ${fileName} is invalid: ${(e as Error).message}`);
  }
  const dest = insideProject(projectDir, fileName);
  mkdirSync(dirname(dest), { recursive: true });
  writeFileSync(dest, JSON.stringify(parsed, null, 2));
  return dest;
}
