#!/usr/bin/env node
import { checkPrereqs, engineStatus, ensureEngine } from "./bootstrap.js";
import { PKG_VERSION } from "./paths.js";

const HELP = `itsdonebro ${PKG_VERSION} — local, agent-directed video editing

Usage:
  npx -y itsdonebro            Run the MCP server over stdio (what your agent launches)
  npx -y itsdonebro doctor     Check ffmpeg / Python / engine status
  npx -y itsdonebro setup      Install the local engine now (add --transcribe for speech-to-text)
  npx -y itsdonebro --version

Connect to Claude Code:
  claude mcp add --scope user itsdonebro -- npx -y itsdonebro
`;

async function doctor(): Promise<number> {
  const checks = await checkPrereqs();
  const out = process.stdout;
  out.write(`itsdonebro ${PKG_VERSION}\n\n`);
  for (const c of checks) {
    out.write(`  ${c.ok ? "✓" : "✗"} ${c.name.padEnd(15)} ${c.detail}\n`);
    if (c.fix) out.write(`      fix: ${c.fix}\n`);
  }
  const e = engineStatus();
  out.write(`\n  engine: ${e.override ? `custom binary ${e.override}` : e.installed ? `installed (${e.installed.extras.join(", ") || "core"}) at ${e.home}` : `not installed yet — installs on first use, or run \`npx -y itsdonebro setup\``}\n`);
  return checks.every((c) => c.ok) ? 0 : 1;
}

async function main(): Promise<number> {
  const [cmd, ...rest] = process.argv.slice(2);
  switch (cmd) {
    case undefined:
    case "serve": {
      const { startServer } = await import("./index.js");
      await startServer();
      return -1; // keep running
    }
    case "doctor":
      return doctor();
    case "setup": {
      const code = await doctor();
      if (code !== 0) {
        process.stderr.write("\nFix the items marked ✗ above, then re-run setup.\n");
        return code;
      }
      const bin = await ensureEngine(rest.includes("--transcribe") ? ["transcribe"] : []);
      process.stdout.write(`\n✓ engine ready: ${bin}\n`);
      return 0;
    }
    case "-v":
    case "--version":
      process.stdout.write(`${PKG_VERSION}\n`);
      return 0;
    case "-h":
    case "--help":
    case "help":
      process.stdout.write(HELP);
      return 0;
    default:
      process.stderr.write(`unknown command: ${cmd}\n\n${HELP}`);
      return 2;
  }
}

main().then(
  (code) => { if (code >= 0) process.exit(code); },
  (err) => {
    const e = err as Error;
    process.stderr.write(`\n✗ ${e.message}\n`);
    if (process.env.ITSDONEBRO_DEBUG) process.stderr.write(`${e.stack}\n`);
    process.stderr.write("\nRun `npx -y itsdonebro doctor` for a full check.\n");
    process.exit(1);
  },
);
