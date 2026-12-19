#!/usr/bin/env bash
# Copy the video-editor skill into an agent skills dir.
set -euo pipefail
cd "$(dirname "$0")/.."
DEST="${1:-$HOME/.agents/skills/video-editor}"
mkdir -p "$(dirname "$DEST")"
cp -R packages/skill/video-editor "$DEST"
echo "installed to $DEST"
