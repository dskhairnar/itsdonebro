# itsdonebro

**From raw footage to finished video. Just get it done, bro.**

An open-source, agent-first, local-first video editing ecosystem. You talk
to an AI agent; the agent follows a video-editing Skill; the Skill drives a
local MCP server; a Python engine on your machine does the actual cutting,
mixing and rendering. Nothing uploads anywhere.

## How it works

```
You ──► AI agent (Claude or any MCP-compatible agent)
        └── video-editor Skill            (workflow + your approvals)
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
| `engine/python` | The itsdonebro engine: Python package that does the cutting and rendering (internal module name `frameflow`) |
| `docs/` | Install, compatibility, architecture, MCP config, development |
| `examples/` | Sample project manifest |
| `tests/` | Integration tests + fixtures |

## Quick start

```bash
claude mcp add --scope user itsdonebro -- npx -y itsdonebro
```

Then ask Claude: *"Edit the videos in ~/Downloads/travel-day-1"*.
Needs Node 20+, FFmpeg, and Python 3.10+ or uv (macOS and Linux supported,
Windows experimental; see [docs/compatibility.md](docs/compatibility.md)). The engine and the editing
guide are bundled in the npm package and install themselves on first use.
Full guide: https://www.itsdonebro.dev/docs · `docs/installation.md`.

Hacking on itsdonebro itself? See `docs/development.md` and `CONTRIBUTING.md`.

## Principles

- **Agent-first** — no editor UI; the conversation is the interface.
- **Local-first** — footage, transcripts, previews and exports stay on disk.
- **Non-destructive** — original media is read-only; every decision is
  saved in a resumable project manifest.
- **Approval checkpoints** — the agent proposes, you approve, then it renders.

## Project policies

| | |
|---|---|
| [Contributing](CONTRIBUTING.md) · [Code of Conduct](CODE_OF_CONDUCT.md) | How to contribute |
| [Security](SECURITY.md) | Private vulnerability reporting and the security model |
| [Privacy](PRIVACY.md) | What stays local, and the few times the network is used |
| [Usage Policy](USAGE_POLICY.md) | Your responsibilities for footage, music and people |
| [Third-party notices](THIRD_PARTY_NOTICES.md) · [Dependencies](DEPENDENCIES.md) | FFmpeg, Python packages, models |
| [Support](SUPPORT.md) · [Changelog](CHANGELOG.md) | Help and release history |

## License

- **Code** (engine, MCP server, skill, scripts, website code): [Apache License 2.0](LICENSE)
- **Documentation** and original website illustrations: [CC BY 4.0](LICENSE-docs)
- **The itsdonebro name and logo:** not covered by either; see [TRADEMARKS.md](TRADEMARKS.md)

See [NOTICE](NOTICE).
