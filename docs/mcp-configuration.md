# MCP configuration

The server runs on STDIO (`npx -y itsdonebro`) and runs the local
itsdonebro engine as a subprocess. By default it uses the managed engine it
installs into `~/.itsdonebro/engine/<version>/venv`; `ITSDONEBRO_ENGINE_BIN`
overrides that.

```json
{ "mcpServers": { "itsdonebro": { "command": "npx", "args": ["-y", "itsdonebro"] } } }
```

Extra tools beyond editing: `doctor` (prerequisite check), `setup_engine`
(eager install), `get_editing_guide` (the bundled skill) and
`get_token_usage` (estimated tokens tool calls added to the agent's context,
logged per project in `logs/token_usage.jsonl`).

Security notes:
- Only fixed subcommands are allowed (allowlist in `src/engine.ts`).
- Paths are confined to the project dir; traversal is rejected.
- Original footage is read-only; everything is written under `project_dir`.
- Long renders return a job id; poll `get_preview_status`.
