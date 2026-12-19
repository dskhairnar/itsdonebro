"""Audio stream inspection and loudness stats."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def audio_stats(src) -> dict:
    """mean/max volume via volumedetect — used for 'silent clip' checks."""
    p = subprocess.run(
        ["ffmpeg", "-i", str(src), "-af", "volumedetect",
         "-vn", "-f", "null", "-"],
        capture_output=True, text=True)
    stats = {}
    for line in p.stderr.splitlines():
        if "mean_volume" in line:
            stats["mean_db"] = float(line.split(":")[1].strip().split()[0])
        if "max_volume" in line:
            stats["max_db"] = float(line.split(":")[1].strip().split()[0])
    return stats


def has_audio(src) -> bool:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "a",
         "-show_entries", "stream=codec_name", "-of", "json", str(src)],
        text=True)
    return bool(json.loads(out).get("streams"))
