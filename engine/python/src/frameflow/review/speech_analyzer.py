"""Speech coverage: how much of a clip contains speech (from transcript segs)."""
from __future__ import annotations


def speech_ratio(segments: list[dict], duration_s: float) -> float:
    spoken = sum(max(0.0, s["end"] - s["start"]) for s in segments
                 if s["start"] >= 0)
    return round(min(1.0, spoken / duration_s), 2) if duration_s else 0.0


def keywords_hit(segments: list[dict], keywords: list[str]) -> list[str]:
    text = " ".join(s["text"].lower() for s in segments)
    return [k for k in keywords if k.lower() in text]
