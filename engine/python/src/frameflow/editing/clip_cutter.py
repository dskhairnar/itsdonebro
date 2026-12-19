"""Cut approved ranges into normalized 1080p30 h264 clips.

Non-destructive: reads source footage, writes new files into the project's
clips dir. `flip` is an explicit per-clip decision (rotation tags lie);
`brighten` lifts dark footage.
"""
from __future__ import annotations

from pathlib import Path

from frameflow.media.probe import run, ff_duration

FPS = 30


# Clockwise degrees needed to make the stored pixels upright.
ROTATE_FILTERS = {90: "transpose=1", 180: "hflip,vflip", 270: "transpose=2"}


def cut(src, dst, start: float, end: float, flip: bool = False,
        brighten: bool = False, fps: int = FPS, rotate: int = 0) -> float:
    src, dst = Path(src), Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dur = max(0.2, end - start)
    vf = []
    rotate = (int(rotate) + (180 if flip else 0)) % 360
    if rotate not in (0, *ROTATE_FILTERS):
        raise ValueError(f"rotate must be 0, 90, 180 or 270, got {rotate}")
    if rotate:
        vf.append(ROTATE_FILTERS[rotate])
    if brighten:
        vf.append("eq=brightness=0.14:gamma=1.35:saturation=1.1")
    vf += ["scale=1920:1080:force_original_aspect_ratio=decrease",
           "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black", f"fps={fps}"]
    run(["ffmpeg", "-y", "-noautorotate", "-ss", f"{start:.3f}", "-i", str(src),
         "-t", f"{dur:.3f}", "-vf", ",".join(vf),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(dst)])
    return ff_duration(dst)
