"""Media probing and inventory — ffprobe wrappers + md5 dedupe."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".m4v", ".webm"}


def run(cmd: list[str], quiet: bool = True) -> None:
    kw = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if quiet else {}
    subprocess.run(cmd, check=True, **kw)


def ff_duration(path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], text=True).strip()
    return float(out)


def ff_streams(path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
        text=True)
    return json.loads(out)


def ff_resolution(path) -> tuple[int, int]:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
        text=True).strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def ff_fps(path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", str(path)],
        text=True).strip().rstrip(",")
    num, _, den = out.partition("/")
    return float(num) / float(den or 1)


def ff_rotation(path) -> int:
    """Display-matrix rotation tag. UNRELIABLE on some phones — always
    verify visually with a -noautorotate frame before trusting it."""
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream_side_data=rotation", "-of", "csv=p=0",
         str(path)], text=True).strip()
    try:
        return int(out)
    except ValueError:
        return 0


def md5_head(path: Path, chunks: int = 16) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for _ in range(chunks):
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def inventory(source_dir: Path) -> dict:
    """Probe every video in a folder; md5-dedupe duplicates (' (1)' copies)."""
    files = sorted(p for p in source_dir.iterdir()
                   if p.suffix.lower() in VIDEO_EXT and not p.name.startswith("."))
    rows, seen = [], {}
    for i, p in enumerate(files, 1):
        digest = md5_head(p)
        dup_of = seen.get(digest)
        if not dup_of:
            seen[digest] = p.name
        try:
            w, h = ff_resolution(p)
            res = f"{w}x{h}"
        except Exception:
            res = "?"
        try:
            fps = ff_fps(p)
        except Exception:
            fps = 0.0
        rows.append({
            "clip_id": f"clip_{i:03d}",
            "file": p.name, "path": str(p),
            "size_mb": round(p.stat().st_size / 1e6, 1),
            "duration_s": round(ff_duration(p), 1),
            "res": res, "fps": round(fps, 2),
            "rotation_tag": ff_rotation(p),
            "md5": digest,
            "duplicate_of": dup_of,
        })
    unique = [r for r in rows if not r["duplicate_of"]]
    return {"dir": str(source_dir), "files": rows,
            "unique": [r["clip_id"] for r in unique],
            "unique_count": len(unique),
            "total_unique_min": round(sum(r["duration_s"] for r in unique) / 60, 1)}
