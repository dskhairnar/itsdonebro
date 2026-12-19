"""Sample frames at fixed interval — thinner/faster alternative to sheets."""
from __future__ import annotations

from pathlib import Path

from frameflow.media.frame_extractor import frame_at
from frameflow.media.probe import ff_duration


def sample(src, out_dir, every_s: float = 15.0, width: int = 480) -> list[str]:
    src, out_dir = Path(src), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dur = ff_duration(src)
    name = src.stem.replace(" ", "_").replace("(", "").replace(")", "")
    paths = []
    i, t = 0, 1.0
    while t < dur:
        dst = out_dir / f"{name}_{i:03d}.jpg"
        frame_at(src, t, dst, width=width)
        paths.append(str(dst))
        i += 1
        t += every_s
    return paths
