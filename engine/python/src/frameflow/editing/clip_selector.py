"""Turn the approved edit plan into a flat cut list."""
from __future__ import annotations


def select(plan: dict) -> list[dict]:
    """plan['blocks'] -> ordered list of {src,ranges,slug,chapter,flip,brighten}."""
    cuts = []
    idx = 1
    for block in plan["blocks"]:
        for ri, (start, end) in enumerate(block["ranges"], 1):
            cuts.append({
                "n": idx, "src": block["src"], "in_s": start, "out_s": end,
                "slug": block["slug"], "range_i": ri,
                "flip": block.get("flip", False),
                "brighten": block.get("brighten", False),
                "mute": block.get("mute", False),
                "clean_voice": block.get("clean_voice", False),
                "chapter": block.get("chapter") if ri == 1 else None,
                "title": bool(block.get("title")) and ri == 1,
            })
            idx += 1
    return cuts
