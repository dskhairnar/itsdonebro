"""Audio mixing helpers."""
from __future__ import annotations

from frameflow.media.probe import run


def normalize_loudness(src, dst, target_lufs: float = -16.0) -> None:
    run(["ffmpeg", "-y", "-i", str(src), "-af",
         f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(dst)])
