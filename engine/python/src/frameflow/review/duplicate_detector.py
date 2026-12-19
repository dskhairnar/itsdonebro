"""Duplicate clip detection via md5 (already in inventory; here for reuse)."""
from __future__ import annotations

from frameflow.media.probe import md5_head
from pathlib import Path


def find_duplicates(paths: list[Path]) -> dict[str, list[str]]:
    seen: dict[str, list[str]] = {}
    for p in paths:
        seen.setdefault(md5_head(Path(p)), []).append(Path(p).name)
    return {k: v for k, v in seen.items() if len(v) > 1}
