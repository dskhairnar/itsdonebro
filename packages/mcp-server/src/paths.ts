import { existsSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

/** Package root: dist/../ when installed, src/../ under tsx. */
export const PKG_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");

export const PKG_VERSION: string = (() => {
  try {
    return JSON.parse(readFileSync(join(PKG_ROOT, "package.json"), "utf8")).version;
  } catch {
    return "0.0.0";
  }
})();

/**
 * Bundled assets. In the published tarball they live at <pkg>/engine and
 * <pkg>/skill (copied by scripts/bundle-assets.mjs). In a repo checkout we
 * fall back to the monorepo sources so `pnpm dev` works without bundling.
 */
function firstExisting(marker: string, ...candidates: string[]): string {
  return candidates.find((c) => existsSync(join(c, marker))) ?? candidates[0];
}

export const ENGINE_SRC = firstExisting(
  "pyproject.toml",
  join(PKG_ROOT, "engine"),
  resolve(PKG_ROOT, "../../engine/python"),
);

export const SKILL_DIR = firstExisting(
  "SKILL.md",
  join(PKG_ROOT, "skill"),
  resolve(PKG_ROOT, "../skill/video-editor"),
);

/** Where the managed engine lives. Override with ITSDONEBRO_HOME. */
export const HOME_DIR = process.env.ITSDONEBRO_HOME ?? join(homedir(), ".itsdonebro");
