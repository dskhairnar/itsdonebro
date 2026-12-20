"""Final render + validation."""
from __future__ import annotations

from pathlib import Path

from frameflow.rendering.preview_renderer import render_preview
from frameflow.rendering import export_validator


def render_final(clip_paths: list[Path], out_mp4, **kw) -> Path:
    return render_preview(clip_paths, out_mp4, **kw)


def validate_export(path, expected_duration: float | None = None) -> dict:
    """Measured checks on the delivered file: decode, size, A/V sync, loudness."""
    return export_validator.validate(path, expected_duration)
