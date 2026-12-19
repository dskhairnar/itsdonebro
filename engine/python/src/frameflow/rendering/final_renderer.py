"""Final render + validation."""
from __future__ import annotations

from pathlib import Path

from frameflow.rendering.preview_renderer import render_preview
from frameflow.media.probe import ff_duration, ff_resolution


def render_final(clip_paths: list[Path], out_mp4, **kw) -> Path:
    return render_preview(clip_paths, out_mp4, **kw)


def validate_export(path) -> dict:
    p = Path(path)
    ok = p.exists() and p.stat().st_size > 10_000
    res = ff_resolution(p) if ok else (0, 0)
    return {"exists": ok, "size_mb": round(p.stat().st_size / 1e6, 1) if ok else 0,
            "duration_s": round(ff_duration(p), 1) if ok else 0,
            "resolution": f"{res[0]}x{res[1]}",
            "valid": ok and res == (1920, 1080)}
