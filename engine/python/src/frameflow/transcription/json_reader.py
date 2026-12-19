"""Read a JSON transcript: list of {start,end,text} or whisper-style output."""
from __future__ import annotations

import json
from pathlib import Path


def read_json(path) -> list[dict]:
    data = json.loads(Path(path).read_text())
    segs = data.get("segments", data) if isinstance(data, dict) else data
    return [{"start": float(s.get("start", -1)), "end": float(s.get("end", -1)),
             "text": s.get("text", "").strip()} for s in segs]
