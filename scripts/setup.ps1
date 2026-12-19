# Windows setup (PowerShell) — mirrors setup.sh
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
foreach ($c in "node","pnpm","ffmpeg","ffprobe","python") {
  if (-not (Get-Command $c -ErrorAction SilentlyContinue)) { throw "MISSING: $c" }
}
pnpm install
pnpm --filter @itsdonebro/mcp-server build
Set-Location engine/python
python -m venv .venv
.\.venv\Scripts\pip install -e ".[transcribe,dev]"
Write-Host "Done. MCP: node packages/mcp-server/dist/index.js"
