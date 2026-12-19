"""Volume automation envelope → ffmpeg volume expression."""
from __future__ import annotations


def envelope(points: list[tuple[float, float]]) -> str:
    """points: [(t_seconds, gain), ...] -> volume=eval expression."""
    expr = "0"
    for t, g in reversed(sorted(points)):
        expr = f"if(lt(t,{t}),{g},{expr})"
    return f"volume='{expr}':eval=frame"
