"""Minimal WebVTT reader."""
from __future__ import annotations

import re
from pathlib import Path


def _ts(s: str) -> float:
    parts = s.replace(",", ".").split(":")
    parts = ([0] * (3 - len(parts))) + [float(p) for p in parts]
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def read_vtt(path) -> list[dict]:
    rows = []
    for block in re.split(r"\n\s*\n", Path(path).read_text()):
        lines = [l for l in block.strip().splitlines() if l.strip()]
        idx = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if idx is None:
            continue
        a, b = lines[idx].split("-->")
        rows.append({"start": _ts(a.strip()), "end": _ts(b.strip().split()[0]),
                     "text": " ".join(lines[idx + 1:]).strip()})
    return rows
