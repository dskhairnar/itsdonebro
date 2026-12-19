# Getting started

1. `./scripts/setup.sh`
2. Add the MCP server to your agent config:

```json
"itsdonebro": {
  "command": "node",
  "args": ["/path/to/itsdonebro/packages/mcp-server/dist/index.js"],
  "env": { "FRAMEFLOW_BIN": "/path/to/itsdonebro/engine/python/.venv/bin/frameflow" }
}
```

3. Install the skill: copy `packages/skill/video-editor` into your agent's
   skills dir (e.g. `~/.agents/skills/video-editor`).
4. Ask the agent: "edit the video in /path/to/footage" — or invoke the
   `edit-my-vlog` MCP prompt.
