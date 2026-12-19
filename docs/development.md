# Development

- `pnpm dev` / `pnpm build` / `pnpm test` — Turborepo across JS packages.
- Python engine: `cd engine/python && uv venv && uv pip install -e '.[transcribe,dev]'`,
  then `pytest`.
- Add an MCP tool: extend `packages/mcp-server/src/tools/index.ts` and add a
  matching subcommand in `engine/python/src/frameflow/cli.py`. Keep the
  allowlist in `src/engine.ts` updated.
- Schemas for project/clip/timeline live in `packages/schemas` — keep
  engine output conforming.
