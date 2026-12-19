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
| `packages/mcp-server` | The `itsdonebro` npm package: MCP server (stdio) + engine bootstrap; bundles the engine and skill |
| `packages/skill/video-editor` | The agent skill: 7-stage editing workflow |
| `packages/schemas` | project / clip / timeline JSON schemas |
| `engine/python` | The `frameflow` editing engine (uv package) |
| `docs/` | Install, architecture, MCP config, development |
| `examples/` | Sample project manifest |
| `tests/` | Integration tests + fixtures |

## Quick start

```bash
claude mcp add --scope user itsdonebro -- npx -y itsdonebro
```

Then ask Claude: *"Edit the videos in ~/Downloads/travel-day-1"*.
Needs Node 20+, FFmpeg, and Python 3.10+ or uv. The engine and the editing
guide are bundled in the npm package and install themselves on first use.
Full guide: https://www.itsdonebro.dev/docs · `docs/installation.md`.

Hacking on itsdonebro itself? See `docs/development.md` and `CONTRIBUTING.md`.

## Principles

- **Agent-first** — no editor UI; the conversation is the interface.
- **Local-first** — footage, transcripts, previews and exports stay on disk.
- **Non-destructive** — original media is read-only; every decision is
  saved in a resumable project manifest.
- **Approval checkpoints** — the agent proposes, you approve, then it renders.

## License

MIT
