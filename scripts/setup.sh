#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"

echo "== checking tools =="
for c in node pnpm ffmpeg ffprobe python3; do
  command -v "$c" >/dev/null || { echo "MISSING: $c"; exit 1; }
done
node --version; ffmpeg -version | head -1; python3 --version

echo "== node packages =="
pnpm install
pnpm --filter itsdonebro build

echo "== python engine =="
cd engine/python
if command -v uv >/dev/null; then
  uv venv .venv
  uv pip install -e '.[transcribe,dev]' --python .venv/bin/python
else
  python3 -m venv .venv
  .venv/bin/pip install -e '.[transcribe,dev]'
fi
.venv/bin/frameflow --help >/dev/null && echo "frameflow OK"

echo "Done. Dev MCP: claude mcp add itsdonebro-dev -e FRAMEFLOW_BIN=$ROOT/engine/python/.venv/bin/frameflow -- node $ROOT/packages/mcp-server/dist/cli.js"
