"""Per-clip review record — see clip.schema.json."""
from __future__ import annotations


def review_clip(clip_id: str, source: str, duration: float, resolution: str,
                scenes=None, transcript=None, quality=None,
                notes: str = "") -> dict:
    return {
        "clip_id": clip_id, "source": source, "duration": duration,
        "resolution": resolution,
        "scenes": scenes or [], "transcript": transcript or [],
        "quality_checks": quality or {},
        "highlights": [], "recommended_segments": [],
        "notes": notes,
    }
