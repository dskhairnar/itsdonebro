"""Timestamped transcript index — excerpt lookups without full dumps.

The agent asks for a window; it gets that window. Full transcripts stay
in transcripts/.
"""
from __future__ import annotations


def excerpt(segments: list[dict], start_s: float, end_s: float) -> list[dict]:
    return [s for s in segments
            if s["start"] >= 0 and s["end"] >= start_s and s["start"] <= end_s]


def to_text(rows: list[dict]) -> str:
    return "\n".join(f"[{r['start']:7.1f} - {r['end']:7.1f}] {r['text']}"
                     for r in rows)


def parse_txt(path) -> list[dict]:
    """Parse our '[start - end] text' transcript files back into segments."""
    import re
    from pathlib import Path
    rows = []
    for line in Path(path).read_text().splitlines():
        m = re.match(r"\[\s*([\d.]+)\s*-\s*([\d.]+)\s*\]\s*(.*)", line.strip())
        if m:
            rows.append({"start": float(m.group(1)), "end": float(m.group(2)),
                         "text": m.group(3).strip()})
        elif line.strip():
            rows.append({"start": -1.0, "end": -1.0, "text": line.strip()})
    return rows
