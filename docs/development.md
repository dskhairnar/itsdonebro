# Development

- `pnpm dev` / `pnpm build` / `pnpm test` — Turborepo across JS packages.
- Python engine: `cd engine/python && uv venv && uv pip install -e '.[transcribe,dev]'`,
  then `pytest`.
- Add an MCP tool: extend `packages/mcp-server/src/tools/index.ts` and add a
  matching subcommand in `engine/python/src/frameflow/cli.py`. Keep the
  allowlist in `src/engine.ts` updated.
- The engine's Python module and CLI are still named `frameflow`
  internally; user-facing text says "itsdonebro engine".
- `pnpm --filter itsdonebro test` runs the server unit tests;
  `node packages/mcp-server/scripts/e2e.mjs <tgz> <footage-dir>` runs the
  packed tarball end to end over MCP stdio (CI does this on every OS).
- Schemas for project/clip/timeline live in `packages/schemas` — keep
  engine output conforming.

## Running your checkout in Claude Code

```bash
./scripts/setup.sh
claude mcp add itsdonebro-dev \
  -e ITSDONEBRO_ENGINE_BIN=$PWD/engine/python/.venv/bin/frameflow \
  -- node $PWD/packages/mcp-server/dist/cli.js
```

## The npm package (`packages/mcp-server` → `itsdonebro`)

- `pnpm --filter itsdonebro build` compiles TypeScript.
- `npm pack` (in `packages/mcp-server`) runs `prepack`, which copies
  `engine/python` and `packages/skill/video-editor` into the package
  (`engine/`, `skill/`, both gitignored), so the tarball is self-contained.
- Test the real install path: `npx -y --package=./itsdonebro-<v>.tgz itsdonebro doctor`.
- Release: bump `version` in `packages/mcp-server/package.json`, then tag
  `v<version>` and push the tag. `.github/workflows/npm-publish.yml` publishes
  with provenance. It needs the `NPM_TOKEN` repo secret.
