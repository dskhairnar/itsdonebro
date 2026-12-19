# Compatibility

| | Status |
|---|---|
| macOS (Apple Silicon, Intel) | Supported. CI runs the full end-to-end test on every push. |
| Linux | Supported. Debian/Ubuntu tested in CI and on a clean `node:20-slim` container. Needs `python3-venv` or uv. |
| Windows | Experimental. CI runs on Windows, but failures don't block a release yet. |

## Agents

Claude Code is the primary target. Claude Desktop, Codex CLI, Cursor, and any
other MCP client that can launch a stdio server also work: the server is
always `npx -y itsdonebro`. See [mcp-configuration.md](mcp-configuration.md).

## Runtimes

| Requirement | Version | Notes |
|---|---|---|
| Node.js | 20+ | Runs the MCP server via `npx`. |
| Python | 3.10+ | Or [uv](https://docs.astral.sh/uv/), which can provide Python itself. On Debian/Ubuntu, install `python3-venv` too. |
| FFmpeg | any recent build | `ffmpeg` and `ffprobe` must be on `PATH`. |
| GPU | not needed | Speech-to-text runs on the CPU (int8). |

## First-run downloads

Approximate sizes. Everything lives under `~/.itsdonebro` and the
Hugging Face cache, and you can delete it any time.

| What | When | Size |
|---|---|---|
| Core engine (Pillow, Pydantic) | First tool call | ~20 MB |
| Speech-to-text (faster-whisper + runtime) | First transcription | ~200 MB |
| Speech model | First transcription | tiny ~75 MB, small (default) ~480 MB, up to ~3 GB for large models |

Run `npx -y itsdonebro setup --transcribe` to fetch all of it up front, for
example before going offline.

## When something is missing

The server always starts, so your agent can still talk to it. `doctor`
(as a CLI command or MCP tool) lists each missing piece with the install
command for your OS. If the engine can't install, editing tools return that
same fix instead of a stack trace.
