# itsdonebro

**From raw footage to finished video. Just get it done, bro.**

An open-source, agent-first, local-first video editing ecosystem. You talk
to an AI agent; the agent follows a video-editing Skill; the Skill drives a
local MCP server; a Python engine on your machine does the actual cutting,
mixing and rendering. Nothing uploads anywhere.

## How it works

```
You ──► AI agent (Claude or any MCP-compatible agent)
        └── FrameFlow-style editing Skill  (workflow + your approvals)
            └── itsdonebro MCP server      (structured tools over STDIO)
                └── Python engine          (FFmpeg · whisper · Pillow)
                    └── Your disk          (footage, project, previews, exports)
```

## Repo layout

| Path | What |
|---|---|
| `apps/website` | Docs + landing site (Next.js) — explains, never edits |
| `packages/mcp-server` | Local MCP server (TypeScript, STDIO) |
| `packages/skill/video-editor` | The agent skill: 7-stage editing workflow |
| `packages/schemas` | project / clip / timeline JSON schemas |
| `engine/python` | The `frameflow` editing engine (uv package) |
| `docs/` | Install, architecture, MCP config, development |
| `examples/` | Sample project manifest |
| `tests/` | Integration tests + fixtures |

## Quick start

```bash
./scripts/setup.sh          # node deps + python env + ffmpeg check
```

Then configure your agent's MCP to run
`node packages/mcp-server/dist/index.js` and install the skill from
`packages/skill/video-editor`. Details: `docs/getting-started.md`.

## Principles

- **Agent-first** — no editor UI; the conversation is the interface.
- **Local-first** — footage, transcripts, previews and exports stay on disk.
- **Non-destructive** — original media is read-only; every decision is
  saved in a resumable project manifest.
- **Approval checkpoints** — the agent proposes, you approve, then it renders.

## License

MIT
