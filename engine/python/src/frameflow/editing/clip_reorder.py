"""Reorder a timeline's clips (returns a new timeline dict)."""
from __future__ import annotations


def reorder(timeline: dict, new_order: list[int]) -> dict:
    """new_order: indices into timeline['clips'] in the desired sequence."""
    clips = timeline["clips"]
    out = dict(timeline)
    out["clips"] = [clips[i] for i in new_order]
    return out
