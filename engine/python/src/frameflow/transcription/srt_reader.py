"""Minimal SRT reader."""
from __future__ import annotations

import re
from pathlib import Path


def _ts(s: str) -> float:
    h, m, rest = s.split(":")
    sec, _, ms = rest.partition(",")
    return int(h) * 3600 + int(m) * 60 + float(sec) + float(ms or 0) / 1000


def read_srt(path) -> list[dict]:
    text = Path(path).read_text()
    rows = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().splitlines()
        if len(lines) >= 2 and "-->" in lines[1 if lines[0].strip().isdigit() else 0]:
            idx = 1 if lines[0].strip().isdigit() else 0
            a, b = [t.strip() for t in lines[idx].split("-->")]
            rows.append({"start": _ts(a), "end": _ts(b),
                         "text": " ".join(lines[idx + 1:]).strip()})
    return rows
