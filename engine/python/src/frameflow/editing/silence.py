"""Find dead air to cut (ffmpeg silencedetect).

Returns silences as (start, end) seconds. The agent decides what to cut:
a long pause can be the emotional beat, so these are candidates, not verdicts.
"""
from __future__ import annotations

import re
import subprocess


def parse_silencedetect(stderr: str) -> list[tuple[float, float]]:
    out, start = [], None
    for line in stderr.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", line)
        if m:
            start = max(0.0, float(m.group(1)))
            continue
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None:
            out.append((start, float(m.group(1))))
            start = None
    return out


def find_silences(src, min_len: float = 0.4, noise_db: float = -35.0
                  ) -> list[tuple[float, float]]:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-vn",
         "-af", f"silencedetect=noise={noise_db}dB:d={min_len}",
         "-f", "null", "-"], capture_output=True, text=True)
    return parse_silencedetect(r.stderr)


def keep_ranges(duration: float, silences: list[tuple[float, float]],
                pad: float = 0.15) -> list[tuple[float, float]]:
    """Complement of the silences, leaving `pad` s of air at each join."""
    keep, cur = [], 0.0
    for s, e in silences:
        if s - cur > 0.2:
            keep.append((round(cur, 3), round(min(s + pad, duration), 3)))
        cur = max(cur, e - pad)
    if duration - cur > 0.2:
        keep.append((round(cur, 3), round(duration, 3)))
    return keep
