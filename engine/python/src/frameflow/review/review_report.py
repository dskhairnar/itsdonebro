"""Assemble the footage review report (JSON + markdown)."""
from __future__ import annotations

import json
from pathlib import Path


def build_report(inventory: dict, reviews: list[dict],
                 transcripts: dict[str, list[dict]]) -> dict:
    by_id = {r["clip_id"]: r for r in reviews}
    clips = []
    for f in inventory["files"]:
        if f["duplicate_of"]:
            continue
        cid = f["clip_id"]
        rec = by_id.get(cid, {})
        clips.append({**f, **rec,
                      "transcript_lines": len(transcripts.get(cid, []))})
    return {"clips": clips,
            "unique_count": inventory["unique_count"],
            "total_unique_min": inventory["total_unique_min"]}


def write_markdown(report: dict, out_md: Path) -> Path:
    with open(out_md, "w") as fh:
        fh.write("# Footage review\n\n")
        fh.write(f"{report['unique_count']} unique clips · "
                 f"{report['total_unique_min']} min raw\n\n")
        for c in report["clips"]:
            fh.write(f"## {c['clip_id']} — {c['file']}\n\n")
            fh.write(f"- {c['duration_s']}s · {c['res']} · rot tag {c['rotation_tag']}\n")
            if c.get("quality_checks"):
                fh.write(f"- quality: {c['quality_checks']}\n")
            if c.get("notes"):
                fh.write(f"- notes: {c['notes']}\n")
            fh.write("\n")
    return out_md


def write_json(report: dict, out_json: Path) -> Path:
    out_json.write_text(json.dumps(report, indent=2))
    return out_json
