# Contributing

1. Fork, branch, PR. Keep commits scoped.
2. Engine changes go in `engine/python` — never in the skill.
3. New agent capability = new MCP tool in `packages/mcp-server/src/tools`
   + new `frameflow` subcommand + allowlist entry in `engine.ts`.
4. Keep everything local-first: no telemetry, no uploads, footage read-only.
5. Run `pytest` (engine) and `pnpm build` (JS) before opening a PR.
