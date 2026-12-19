# itsdonebro

**Your footage. Your agent. Your finished film.**

Local, agent-directed video editing. This package is the itsdonebro MCP
server plus a bundled Python editing engine. Your agent directs the edit;
your machine does the processing. Footage never leaves your disk.

## Connect to Claude Code

```bash
claude mcp add --scope user itsdonebro -- npx -y itsdonebro
```

Then open Claude Code, run `/mcp` to confirm it's connected, and ask:

> Edit the videos in ~/Downloads/travel-day-1

## Requirements

- Node.js 20+
- FFmpeg (`brew install ffmpeg` · `sudo apt install ffmpeg` · `winget install Gyan.FFmpeg`)
- Python 3.10+ **or** [uv](https://docs.astral.sh/uv/)

On first use the server installs its engine into `~/.itsdonebro/engine/<version>`
(a private virtualenv — nothing global). Transcription support
(faster-whisper) is added the first time you transcribe.

```bash
npx -y itsdonebro doctor              # check prerequisites
npx -y itsdonebro setup --transcribe  # pre-install everything now
```

## Environment

| Variable | Purpose |
|---|---|
| `ITSDONEBRO_HOME` | Where the managed engine lives (default `~/.itsdonebro`) |
| `ITSDONEBRO_ENGINE_BIN` | Use your own engine binary instead of the managed one (`FRAMEFLOW_BIN` still works but is deprecated) |

## Privacy & license

No telemetry, and no footage leaves your machine. See
[PRIVACY.md](https://github.com/dskhairnar/itsdonebro/blob/main/PRIVACY.md).
Licensed under Apache-2.0. The itsdonebro name and logo are covered by the
[trademark policy](https://github.com/dskhairnar/itsdonebro/blob/main/TRADEMARKS.md).

Docs, architecture and source: https://github.com/dskhairnar/itsdonebro
