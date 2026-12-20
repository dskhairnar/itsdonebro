"""Snap cut points to pauses so sentences finish.

Cutting on a fixed timestamp clips the end of a sentence. Given word timings
(`transcribe(..., words=True)`), move each edge to the nearest gap between
words that is at least `min_gap` long, then pad into the silence.
"""
from __future__ import annotations


def flatten_words(rows: list[dict]) -> list[list]:
    return [w for r in rows for w in r.get("words", [])]


def pauses(words: list[list], min_gap: float = 0.6) -> list[tuple[float, float]]:
    """(gap_start, gap_end) between consecutive words, at least min_gap long."""
    return [(a[1], b[0]) for a, b in zip(words, words[1:]) if b[0] - a[1] >= min_gap]


def snap_range(start: float, end: float, words: list[list],
               min_gap: float = 0.6, pad: float = 0.4,
               max_shift: float = 6.0) -> tuple[float, float]:
    """Return (start, end) moved to the nearest pause within max_shift s.

    The start lands `pad` before the first word after a pause; the end lands
    `pad` after the last word before one. Edges with no pause nearby are left
    alone (never invent a cut further than max_shift away).
    """
    gaps = pauses(words, min_gap)
    new_start, new_end = start, end
    # start: the end of a pause = first word of the sentence
    starts = [g[1] for g in gaps]
    cand = min(starts, key=lambda t: abs(t - start), default=None)
    if cand is not None and abs(cand - start) <= max_shift:
        new_start = max(0.0, cand - pad)
    # end: the start of a pause = last word of the sentence
    ends = [g[0] for g in gaps]
    cand = min(ends, key=lambda t: abs(t - end), default=None)
    if cand is not None and abs(cand - end) <= max_shift:
        new_end = cand + pad
    if new_end - new_start < 0.5:  # snapping collapsed it; keep the original
        return start, end
    return round(new_start, 3), round(new_end, 3)
