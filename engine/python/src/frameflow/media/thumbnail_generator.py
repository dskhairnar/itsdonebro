"""Batch thumbnails for a project's clip inventory."""
from __future__ import annotations

from pathlib import Path

from .frame_extractor import thumbnail


def thumbnails_for_inventory(inventory: dict, out_dir) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out = {}
    for row in inventory["files"]:
        if row["duplicate_of"]:
            continue
        dst = out_dir / f"{row['clip_id']}.jpg"
        thumbnail(row["path"], dst)
        out[row["clip_id"]] = str(dst)
    return out
