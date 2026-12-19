"""Frame extraction, contact sheets, raw-orientation frames, thumbnails.

Contact sheets are how an agent "watches" footage — tiled frames per clip.
raw_*.jpg frames use -noautorotate so fake rotation tags can be verified
visually before cutting.
"""
from __future__ import annotations

from pathlib import Path

from .probe import run, ff_duration


def frame_at(src, t: float, dst, width: int = 480, vf: str = "",
             noautorotate: bool = True) -> Path:
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "quiet", "-y"]
    if noautorotate:
        cmd.append("-noautorotate")
    cmd += ["-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1",
            "-vf", (vf + "," if vf else "") + f"scale={width}:-1", str(dst)]
    run(cmd)
    return dst


def contact_sheet(src, out_png, frames_dir, per_clip: int = 12,
                  tiles: str = "4x4") -> Path:
    """Evenly spaced frames tiled into one sheet image."""
    src, out_png, frames_dir = Path(src), Path(out_png), Path(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)
    name = src.stem.replace(" ", "_").replace("(", "").replace(")", "")
    dur = ff_duration(src)
    n = max(2, min(per_clip, int(dur // 10) + 2))
    for i in range(n):
        frame_at(src, i * dur / n + 1.0, frames_dir / f"{name}_{i:02d}.jpg")
    run(["ffmpeg", "-v", "quiet", "-y", "-framerate", "1",
         "-i", str(frames_dir / f"{name}_%02d.jpg"),
         "-vf", "scale=480:270:force_original_aspect_ratio=decrease,"
                "pad=480:270:(ow-iw)/2:(oh-ih)/2,tile=" + tiles,
         "-frames:v", "1", str(out_png)])
    return out_png


def raw_orientation_frame(src, out_jpg, t: float | None = None) -> Path:
    """One pixel-true frame (no display-matrix rotation) for orientation checks."""
    dur = ff_duration(src)
    return frame_at(src, t if t is not None else min(10, dur / 2),
                    out_jpg, width=640)


def thumbnail(src, out_jpg, t: float = 1.0, width: int = 640) -> Path:
    return frame_at(src, t, out_jpg, width=width)


def scene_frames(src, scene_bounds: list[float], out_dir, name: str,
                 width: int = 480) -> list[str]:
    """Open/mid/close frame per detected scene + extra when scenes are long.

    One frame per scene is too little visual info — see docs/architecture.md.
    """
    from .probe import ff_duration
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dur = ff_duration(src)
    bounds = [0.0] + [b for b in scene_bounds if 0 < b < dur] + [dur]
    paths = []
    for i in range(len(bounds) - 1):
        a, b = bounds[i], bounds[i + 1]
        mid = (a + b) / 2
        shots = [(a + 0.2, "open"), (mid, "mid")]
        if b - a > 30:  # long scenes get a third look
            shots.append((b - 0.5, "close"))
        for t, tag in shots:
            dst = out_dir / f"{name}_s{i:02d}_{tag}.jpg"
            frame_at(src, t, dst, width=width)
            paths.append(str(dst))
    return paths
