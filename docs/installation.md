# Installation

## Users: one command

```bash
claude mcp add --scope user itsdonebro -- npx -y itsdonebro
```

Requirements: Node.js 20+, FFmpeg, and Python 3.10+ **or** uv. See
[compatibility.md](compatibility.md) for supported systems, agents and
first-run download sizes.

What happens:

1. Claude Code launches `npx -y itsdonebro` as a local stdio MCP server.
2. On first use the server copies its bundled Python engine to
   `~/.itsdonebro/engine/<version>/` and installs it into a private venv
   (uv if present, otherwise `python -m venv` + pip). Nothing goes global.
3. faster-whisper (speech-to-text) is added the first time you transcribe.
4. The video-editor skill ships inside the package; the agent loads it via
   the `get_editing_guide` tool, so there's no separate skill install.

```bash
npx -y itsdonebro doctor              # check ffmpeg / python / engine
npx -y itsdonebro setup --transcribe  # pre-install everything now
```

| Env var | Purpose |
|---|---|
| `ITSDONEBRO_HOME` | Engine location (default `~/.itsdonebro`) |
| `ITSDONEBRO_ENGINE_BIN` | Use your own engine binary instead of the managed one (`FRAMEFLOW_BIN` still works but is deprecated) |

Other MCP clients: run the same command, `npx -y itsdonebro`, as a stdio server.

## Why local, not hosted

The engine reads your footage from disk. A remote MCP URL can't see local
files, so the MCP server is always a local process.

## Contributors

See `docs/development.md`. In short:

```bash
git clone https://github.com/dskhairnar/itsdonebro && cd itsdonebro
./scripts/setup.sh
```
