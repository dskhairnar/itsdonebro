"""Read exported Wispr Flow transcripts.

Wispr exports vary; we accept .txt (free text or [start - end] text lines)
and .srt/.vtt via the sibling readers. Direct Wispr API access is not
assumed — the user exports the file and points us at it.
"""
from __future__ import annotations

import re
from pathlib import Path

TS_LINE = re.compile(r"\[\s*([\d.]+)\s*-\s*([\d.]+)\s*\]\s*(.*)")


def read_txt(path) -> list[dict]:
    """Parse '[start - end] text' lines; un-timestamped text gets start=-1."""
    rows = []
    for line in Path(path).read_text().splitlines():
        m = TS_LINE.match(line.strip())
        if m:
            rows.append({"start": float(m.group(1)), "end": float(m.group(2)),
                         "text": m.group(3).strip()})
        elif line.strip():
            rows.append({"start": -1.0, "end": -1.0, "text": line.strip()})
    return rows
