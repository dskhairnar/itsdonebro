import { execFile } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { promisify } from "node:util";
import { ENGINE_SRC, HOME_DIR, PKG_VERSION } from "./paths.js";
import { log } from "./log.js";

const execFileP = promisify(execFile);
const IS_WIN = process.platform === "win32";

// ── Prerequisite checks ──────────────────────────────────────────────────

export interface Check {
  name: string;
  ok: boolean;
  detail: string;
  fix?: string;
}

async function which(cmd: string, versionArgs = ["--version"]): Promise<string | null> {
  try {
    const { stdout, stderr } = await execFileP(cmd, versionArgs, { timeout: 15_000 });
    return (stdout || stderr).split("\n")[0].replace(/ Copyright.*$/, "").trim() || "found";
  } catch {
    return null;
  }
}

const INSTALL_HINTS: Record<string, Record<string, string>> = {
  ffmpeg: {
    darwin: "brew install ffmpeg",
    linux: "sudo apt install ffmpeg   (or your distro's package manager)",
    win32: "winget install Gyan.FFmpeg",
  },
  python: {
    darwin: "brew install python@3.12   — or install uv: curl -LsSf https://astral.sh/uv/install.sh | sh",
    linux: "sudo apt install python3 python3-venv   — or install uv: curl -LsSf https://astral.sh/uv/install.sh | sh",
    win32: "winget install Python.Python.3.12   — or install uv: winget install astral-sh.uv",
  },
};

function hint(tool: string): string {
  return INSTALL_HINTS[tool]?.[process.platform] ?? INSTALL_HINTS[tool]?.linux ?? "";
}

interface PythonInfo {
  cmd: string;
  version: string;
  /** venv + ensurepip importable, i.e. `python -m venv` will work. */
  canVenv: boolean;
}

/**
 * Find a Python >= 3.10 interpreter, preferring one that can create venvs.
 * Debian/Ubuntu ship python3 without venv/ensurepip (python3-venv package),
 * so a version check alone isn't enough.
 */
async function findPython(): Promise<PythonInfo | null> {
  const candidates = IS_WIN
    ? ["py", "python", "python3"]
    : ["python3.13", "python3.12", "python3.11", "python3.10", "python3", "python"];
  const probe =
    "import sys,importlib.util as u;" +
    "ok=all(u.find_spec(m) for m in ('venv','ensurepip'));" +
    "print('%d.%d.%d %d'%(sys.version_info[:3]+(ok,)))";
  let fallback: PythonInfo | null = null;
  for (const c of candidates) {
    const out = await which(c, ["-c", probe]);
    if (!out) continue;
    const [version, ok] = out.split(" ");
    const [maj, min] = version.split(".").map(Number);
    if (maj !== 3 || min < 10) continue;
    const info = { cmd: c, version, canVenv: ok === "1" };
    if (info.canVenv) return info;
    fallback ??= info;
  }
  return fallback;
}

function venvHint(py: PythonInfo): string {
  const [maj, min] = py.version.split(".");
  return process.platform === "linux"
    ? `sudo apt install python${maj}.${min}-venv   (or python3-venv) — or install uv: curl -LsSf https://astral.sh/uv/install.sh | sh`
    : `reinstall Python with venv support, or install uv: ${hint("python").split("— or install uv: ")[1] ?? "https://docs.astral.sh/uv/"}`;
}

export async function checkPrereqs(): Promise<Check[]> {
  const [ffmpeg, ffprobe, uv, py] = await Promise.all([
    which("ffmpeg", ["-version"]),
    which("ffprobe", ["-version"]),
    which("uv"),
    findPython(),
  ]);
  const checks: Check[] = [
    { name: "node", ok: true, detail: process.version },
    {
      name: "ffmpeg", ok: !!ffmpeg,
      detail: ffmpeg ?? "not found on PATH",
      fix: ffmpeg ? undefined : hint("ffmpeg"),
    },
    {
      name: "ffprobe", ok: !!ffprobe,
      detail: ffprobe ?? "not found on PATH (ships with ffmpeg)",
      fix: ffprobe ? undefined : hint("ffmpeg"),
    },
    {
      name: "python runtime",
      ok: !!(uv || py?.canVenv),
      detail: uv
        ? `uv (${uv})`
        : py
          ? `${py.cmd} ${py.version}${py.canVenv ? "" : " — but its venv module is missing"}`
          : "need uv or Python >= 3.10",
      fix: uv || py?.canVenv ? undefined : py ? venvHint(py) : hint("python"),
    },
  ];
  return checks;
}

// ── Managed engine ───────────────────────────────────────────────────────

export type Extra = "transcribe" | "scenes";

interface Marker {
  version: string;
  extras: Extra[];
}

function engineHome(): string {
  return join(HOME_DIR, "engine", PKG_VERSION);
}

function venvBin(venv: string, name: string): string {
  return IS_WIN ? join(venv, "Scripts", `${name}.exe`) : join(venv, "bin", name);
}

function readMarker(): Marker | null {
  try {
    return JSON.parse(readFileSync(join(engineHome(), "installed.json"), "utf8"));
  } catch {
    return null;
  }
}

/** Cross-process lock via atomic mkdir; stale after 20 min. */
async function withLock<T>(fn: () => Promise<T>): Promise<T> {
  mkdirSync(HOME_DIR, { recursive: true });
  const lock = join(HOME_DIR, "engine.lock");
  const start = Date.now();
  for (;;) {
    try {
      mkdirSync(lock);
      break;
    } catch {
      try {
        if (Date.now() - statSync(lock).mtimeMs > 20 * 60_000) rmSync(lock, { recursive: true, force: true });
      } catch { /* gone */ }
      if (Date.now() - start > 25 * 60_000) throw new Error("timed out waiting for engine install lock");
      await new Promise((r) => setTimeout(r, 1000));
    }
  }
  try {
    return await fn();
  } finally {
    rmSync(lock, { recursive: true, force: true });
  }
}

async function run(cmd: string, args: string[]): Promise<void> {
  log(`$ ${cmd} ${args.join(" ")}`);
  try {
    await execFileP(cmd, args, { maxBuffer: 64 * 1024 * 1024, timeout: 30 * 60_000 });
  } catch (e) {
    // Python reports some failures (e.g. missing ensurepip) on stdout.
    const err = e as { stderr?: string; stdout?: string; message: string };
    const detail = [err.stderr, err.stdout].filter((x) => x && x.trim()).join("\n").trim() || err.message;
    throw new Error(`${cmd} ${args[0] ?? ""} failed:\n${detail.slice(-2000)}`);
  }
}

async function install(extras: Extra[]): Promise<string> {
  const home = engineHome();
  const venv = join(home, "venv");
  const src = join(home, "src");
  const frameflow = venvBin(venv, "frameflow");
  const spec = extras.length ? `${src}[${extras.join(",")}]` : src;

  // Copy the bundled engine out of the (possibly read-only) npx cache.
  rmSync(src, { recursive: true, force: true });
  mkdirSync(home, { recursive: true });
  cpSync(ENGINE_SRC, src, {
    recursive: true,
    filter: (p) => !/(__pycache__|\.venv|\.pytest_cache)/.test(p),
  });

  const uv = await which("uv");
  if (uv) {
    if (!existsSync(venvBin(venv, "python"))) await run("uv", ["venv", venv, "--python", ">=3.10", "--quiet"]);
    await run("uv", ["pip", "install", "--python", venvBin(venv, "python"), "--quiet", spec]);
  } else {
    const py = await findPython();
    if (!py) {
      throw new Error(`No Python >= 3.10 or uv found. Install one: ${hint("python")}`);
    }
    if (!py.canVenv) {
      throw new Error(`${py.cmd} ${py.version} can't create virtual environments (venv/ensurepip missing). Fix: ${venvHint(py)}`);
    }
    if (!existsSync(venvBin(venv, "python"))) {
      rmSync(venv, { recursive: true, force: true }); // clear a half-created venv from an interrupted run
      await run(py.cmd, ["-m", "venv", venv]);
    }
    await run(venvBin(venv, "python"), ["-m", "pip", "install", "--quiet", "--disable-pip-version-check", spec]);
  }
  if (!existsSync(frameflow)) throw new Error(`engine install finished but ${frameflow} is missing`);
  const marker: Marker = { version: PKG_VERSION, extras };
  writeFileSync(join(home, "installed.json"), JSON.stringify(marker, null, 2));
  return frameflow;
}

let inflight: Promise<string> | null = null;

/**
 * Resolve the frameflow binary, installing the bundled engine into
 * ~/.itsdonebro/engine/<version>/venv on first use. ITSDONEBRO_ENGINE_BIN (or legacy FRAMEFLOW_BIN) wins
 * (repo checkouts / custom installs). Extras are added incrementally —
 * faster-whisper is only pulled in when transcription is first requested.
 */
export async function ensureEngine(extras: Extra[] = []): Promise<string> {
  const override = engineOverride();
  if (override) return override;
  const frameflow = venvBin(join(engineHome(), "venv"), "frameflow");
  const have = readMarker();
  const satisfied = (m: Marker | null) =>
    !!m && m.version === PKG_VERSION && existsSync(frameflow) && extras.every((x) => m.extras.includes(x));
  if (satisfied(have)) return frameflow;

  // Serialize in-process; the lock serializes across processes.
  const prev = inflight ?? Promise.resolve("");
  const next = prev.catch(() => "").then(() =>
    withLock(async () => {
      const m = readMarker();
      if (satisfied(m)) return frameflow;
      const want = Array.from(new Set([...(m?.version === PKG_VERSION ? m.extras : []), ...extras]));
      log(`installing local engine${want.length ? ` (+${want.join(", ")})` : ""} — first run only…`);
      const bin = await install(want);
      log("engine ready");
      return bin;
    }),
  );
  inflight = next;
  return next;
}

export function engineStatus(): { home: string; installed: Marker | null; override?: string } {
  return { home: engineHome(), installed: readMarker(), override: engineOverride() };
}

/** User-supplied engine binary. FRAMEFLOW_BIN is the deprecated pre-0.1 name. */
export function engineOverride(): string | undefined {
  return process.env.ITSDONEBRO_ENGINE_BIN || process.env.FRAMEFLOW_BIN || undefined;
}
