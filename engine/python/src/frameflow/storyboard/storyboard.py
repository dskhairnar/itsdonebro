"""Storyboard — the agent's approved arrangement of clips into scenes."""
from __future__ import annotations

import json
from pathlib import Path


def build(scenes: list[dict]) -> dict:
    """scenes: [{title, time_label, clip_ids, notes}] -> storyboard dict."""
    return {"scenes": scenes,
            "scene_count": len(scenes),
            "chapter_labels": [s.get("chapter") for s in scenes if s.get("chapter")]}


def save(board: dict, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(board, indent=2))
    return path
