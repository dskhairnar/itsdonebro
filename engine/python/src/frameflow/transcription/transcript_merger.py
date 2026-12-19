"""Merge per-clip transcripts into one project transcript."""
from __future__ import annotations

from pathlib import Path


def merge(transcripts: dict[str, list[dict]], clip_offsets: dict[str, float] | None = None):
    """Combine clips' segments; optionally shift each clip by a timeline offset."""
    clip_offsets = clip_offsets or {}
    out = []
    for clip_id, segs in transcripts.items():
        off = clip_offsets.get(clip_id, 0.0)
        for s in segs:
            out.append({"clip_id": clip_id,
                        "start": (s["start"] + off) if s["start"] >= 0 else -1,
                        "end": (s["end"] + off) if s["end"] >= 0 else -1,
                        "text": s["text"]})
    return sorted(out, key=lambda r: (r["start"] < 0, r["start"]))


def write_merged(rows, out_md: Path, heading="Footage transcript") -> Path:
    with open(out_md, "w") as fh:
        fh.write(f"# {heading}\n\n")
        cur = None
        for r in rows:
            if r["clip_id"] != cur:
                cur = r["clip_id"]
                fh.write(f"\n## {cur}\n\n")
            ts = f"[{r['start']:7.1f} - {r['end']:7.1f}]" if r["start"] >= 0 else ""
            fh.write(f"{ts} {r['text']}\n".strip() + "\n")
    return out_md
