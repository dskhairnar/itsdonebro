"""Assemble cut clips into a concat-ready file list."""
from __future__ import annotations

from pathlib import Path


def concat_list(clip_paths: list[Path], out_txt) -> Path:
    out_txt = Path(out_txt)
    out_txt.write_text("".join(f"file '{p}'\n" for p in clip_paths))
    return out_txt
