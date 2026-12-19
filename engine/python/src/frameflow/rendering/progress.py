"""Render progress polling — long renders write progress to a status file."""
from __future__ import annotations

import json
import time
from pathlib import Path


class Progress:
    def __init__(self, status_file):
        self.path = Path(status_file)

    def update(self, stage: str, pct: float, detail: str = "") -> None:
        self.path.write_text(json.dumps({
            "stage": stage, "pct": round(pct, 1), "detail": detail,
            "at": time.time()}))

    def read(self) -> dict:
        if self.path.exists():
            return json.loads(self.path.read_text())
        return {"stage": "pending", "pct": 0}
