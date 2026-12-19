# Getting started

1. Connect: `claude mcp add --scope user itsdonebro -- npx -y itsdonebro`
2. In Claude Code, run `/mcp` and check that `itsdonebro` shows as connected.
3. Ask: "Edit the videos in /path/to/footage", or use the `edit-my-vlog` MCP prompt.

The agent reads the bundled editing guide (`get_editing_guide`), creates a
project, analyzes locally, and asks for your approval at three checkpoints
(story, first cut, music) before the final render.

Developing locally instead? See `docs/development.md`.
