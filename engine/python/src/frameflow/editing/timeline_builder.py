"""Assemble a timeline.json (see timeline.schema.json) from a cut list."""
from __future__ import annotations

import json
from pathlib import Path


def build(cuts: list[dict], timeline_id: str, fps: int = 30,
          resolution: str = "1920x1080") -> dict:
    clips = []
    for c in cuts:
        clips.append({
            "clip_id": f"{c['n']:03d}_{c['slug']}",
            "source": c["src"], "in_s": c["in_s"], "out_s": c["out_s"],
            "flip": c["flip"], "rotate": c.get("rotate", 0), "brighten": c["brighten"],
            "slug": c["slug"],
            "chapter": ({"time": c["chapter"][0], "title": c["chapter"][1]}
                        if c.get("chapter") else None),
            "transition_in": None,
        })
    return {"timeline_id": timeline_id, "fps": fps,
            "resolution": resolution, "clips": clips, "music": None}


def save(timeline: dict, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(timeline, indent=2))
    return path


def chapter_marks(timeline: dict) -> list[tuple[str, str]]:
    """(mm:ss, title) marks for YouTube chapters."""
    marks, t = [("0:00", "Intro")], 0.0
    for c in timeline["clips"]:
        if c.get("chapter"):
            m, s = divmod(int(t), 60)
            marks.append((f"{m}:{s:02d}", c["chapter"]["title"]))
        t += (c["out_s"] - c["in_s"])
    return marks
