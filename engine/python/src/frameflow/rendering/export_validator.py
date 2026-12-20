"""Verify a delivered file by measurement.

A render that "finished" can still be broken: truncated, audio drifting from
picture, clipping, or too quiet. We check the delivered file itself, not the
filter graph that made it. Note AAC can peak higher than its source, so peak is
measured on the export.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from frameflow.media.probe import ff_duration, ff_resolution, ff_streams


def decode_errors(path) -> str:
    """Decode every frame/sample; empty string means clean."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path),
                        "-f", "null", "-"], capture_output=True, text=True)
    return r.stderr.strip()


def loudness(path) -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                        "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    pk = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    return {"lufs": float(i.group(1)) if i else None,
            "true_peak_dbfs": float(pk.group(1)) if pk else None}


def stream_durations(path) -> dict:
    out = {}
    for s in ff_streams(path).get("streams", []):
        d = s.get("duration")
        if d:
            out[s.get("codec_type")] = float(d)
    return out


def validate(path, expected_duration: float | None = None,
             target_lufs: float = -16.0, tolerance_lufs: float = 3.0,
             size: tuple[int, int] = (1920, 1080)) -> dict:
    p = Path(path)
    ok = p.exists() and p.stat().st_size > 10_000
    if not ok:
        return {"exists": False, "valid": False, "problems": ["file missing or tiny"]}
    problems: list[str] = []
    res = ff_resolution(p)
    dur = ff_duration(p)
    if res != size:
        problems.append(f"resolution {res[0]}x{res[1]}, expected {size[0]}x{size[1]}")
    err = decode_errors(p)
    if err:
        problems.append("decode errors: " + err.splitlines()[0][:160])
    if expected_duration is not None and abs(dur - expected_duration) > 1.0:
        problems.append(f"duration {dur:.1f}s, expected {expected_duration:.1f}s")
    sd = stream_durations(p)
    has_audio = "audio" in sd
    if "video" in sd and has_audio and abs(sd["video"] - sd["audio"]) > 0.5:
        problems.append(f"audio/video length differ by {abs(sd['video'] - sd['audio']):.2f}s")
    lv = loudness(p) if has_audio else {"lufs": None, "true_peak_dbfs": None}
    if not has_audio:
        problems.append("no audio stream")
    if lv["true_peak_dbfs"] is not None and lv["true_peak_dbfs"] > -0.9:
        problems.append(f"peak {lv['true_peak_dbfs']} dBFS leaves no headroom (clipping risk)")
    if lv["lufs"] is not None and abs(lv["lufs"] - target_lufs) > tolerance_lufs:
        problems.append(f"loudness {lv['lufs']} LUFS, target {target_lufs} +/-{tolerance_lufs}")
    return {"exists": True, "size_mb": round(p.stat().st_size / 1e6, 1),
            "duration_s": round(dur, 1), "resolution": f"{res[0]}x{res[1]}",
            **lv, "problems": problems, "valid": not problems}


def qa_sheet(path, out_png, joins: list[float] | None = None, tiles: int = 12) -> Path:
    """Contact sheet of frames at the first/last second and around each join —
    the places edits break. Look at it before calling an export done."""
    path, out_png = Path(path), Path(out_png)
    dur = ff_duration(path)
    times = [0.3, max(0.3, dur - 0.5)]
    for j in joins or []:
        times += [max(0.0, j - 0.3), j + 0.3]
    if not joins:
        times += [dur * k / (tiles - 1) for k in range(1, tiles - 2)]
    times = sorted({round(t, 2) for t in times if 0 <= t < dur})[:tiles * 2]
    tmp = out_png.parent / "_qa_frames"
    tmp.mkdir(parents=True, exist_ok=True)
    frames = []
    for i, t in enumerate(times):
        f = tmp / f"{i:03d}.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(path),
                        "-frames:v", "1", "-vf", "scale=480:-2", str(f)], check=True)
        frames.append(f)
    cols = 4
    from PIL import Image
    ims = [Image.open(f) for f in frames]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * h), (0, 0, 0))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out_png)
    for f in frames:
        f.unlink(missing_ok=True)
    try:
        tmp.rmdir()
    except OSError:
        pass
    return out_png
