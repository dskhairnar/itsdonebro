# MCP configuration

The server runs on STDIO and shells out to the `frameflow` CLI.
`FRAMEFLOW_BIN` overrides the binary path (default: `frameflow` on PATH).

Security notes:
- Only fixed subcommands are allowed (allowlist in `src/engine.ts`).
- Paths are confined to the project dir; traversal is rejected.
- Original footage is read-only; everything is written under `project_dir`.
- Long renders return a job id; poll `get_preview_status`.
