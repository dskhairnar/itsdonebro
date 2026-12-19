# Installation

```bash
git clone https://github.com/DineshKhairnar/itsdonebro && cd itsdonebro
./scripts/setup.sh
```

setup.sh will:
1. Check node ≥20, pnpm, ffmpeg/ffprobe, python ≥3.10.
2. `pnpm install` and build the MCP server.
3. Create `engine/python/.venv` and install `frameflow[transcribe]`.

Optional: `pip install 'frameflow[scenes]'` for PySceneDetect.
