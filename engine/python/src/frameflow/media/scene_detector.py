"""Scene-change detection. Uses PySceneDetect when installed; falls back to
ffmpeg's scdet filter so the engine still works without the optional dep."""
from __future__ import annotations

import subprocess
from pathlib import Path


def detect_scenes(src, threshold: float = 27.0) -> list[float]:
    """Return scene-boundary timestamps (seconds)."""
    try:
        from scenedetect import detect, ContentDetector  # type: ignore
        scenes = detect(str(src), ContentDetector(threshold=threshold))
        return [s[0].get_seconds() for s in scenes]
    except ImportError:
        pass
    out = subprocess.check_output(
        ["ffmpeg", "-i", str(src), "-vf",
         f"scdet=threshold={threshold},metadata=print:file=-",
         "-an", "-f", "null", "-"], stderr=subprocess.STDOUT, text=True)
    ts = []
    for line in out.splitlines():
        if "scene_score" in line and "pts_time" in line:
            for tok in line.split():
                if tok.startswith("pts_time:"):
                    ts.append(float(tok.split(":")[1]))
    return sorted(set(ts))
