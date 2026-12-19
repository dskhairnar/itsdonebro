"""Level-3 agent context — the ONLY thing the agent gets by default.

Three data levels (docs/architecture.md):
  L1 transcript.json        full segments — stays on disk
  L2 clip_inventory.json    per-clip analysis — stays on disk
  L3 project_summary.json   compact context — this is what the agent reads

The agent can always drill down via get_clip_details /
get_transcript_excerpt / get_contact_sheet.
"""
from __future__ import annotations

import json
from pathlib import Path


def build_project_summary(inventory: dict, review: dict | None,
                          transcripts: dict[str, list[dict]],
                          storyboard: dict | None) -> dict:
    """Compact context: counts, per-clip one-liners, warnings, candidates."""
    quality_by_id = {c["clip_id"]: c.get("quality_checks", {})
                     for c in (review or {}).get("clips", [])}
    clips, warnings, candidates = [], [], []
    for row in inventory["files"]:
        if row["duplicate_of"]:
            continue
        cid = row["clip_id"]
        segs = transcripts.get(cid, [])
        spoken = sum(max(0.0, s["end"] - s["start"]) for s in segs
                     if s["start"] >= 0)
        q = quality_by_id.get(cid, {})
        first_words = next((s["text"].strip() for s in segs if s["start"] >= 0), "")
        clips.append({
            "clip_id": cid, "file": row["file"],
            "duration_s": row["duration_s"],
            "speech_ratio": round(spoken / row["duration_s"], 2)
            if row["duration_s"] else 0,
            "first_words": first_words[:80],
            "quality_flags": [k for k, v in q.items()
                              if k.startswith(("too_", "low")) and v],
        })
        if q.get("too_dark") or q.get("silent") or q.get("lowres"):
            warnings.append({"clip_id": cid, "flags": q})
        if spoken > 10 and not q.get("silent"):
            candidates.append({"clip_id": cid, "reason": "speech-heavy",
                               "speech_s": round(spoken, 1)})
    out = {
        "video_count": inventory["unique_count"],
        "total_duration_min": inventory["total_unique_min"],
        "clips": clips,
        "quality_warnings": warnings,
        "speech_candidates": candidates,
        "storyboard": storyboard,
        "needs_user_input": ["preferred duration", "narrative style",
                             "opening", "music"],
    }
    return out


def save_summary(summary: dict, path) -> Path:
    path = Path(path)
    path.write_text(json.dumps(summary, indent=2, default=str))
    return path
