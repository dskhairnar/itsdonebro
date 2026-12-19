"""Automated quality checks: darkness, silence, resolution.

Flags are WARNINGS, not verdicts — a dark or shaky clip can still be the
most meaningful moment. review_required=true means the agent should look
before deciding; nothing here auto-excludes footage.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from frameflow.media.audio_reader import audio_stats
from frameflow.media.probe import ff_resolution


def check(src, dark_thresh: float = 25.0) -> dict:
    src = Path(src)
    # average luma via signalstats on ~10 sampled frames
    p = subprocess.run(
        ["ffmpeg", "-i", str(src), "-vf",
         "select='not(mod(n,60))',signalstats,metadata=print:file=-",
         "-frames:v", "10", "-an", "-f", "null", "-"],
        capture_output=True, text=True)
    yvals = [float(l.split("YAVG:")[1].split()[0]) for l in p.stderr.splitlines()
             if "YAVG:" in l]
    avg_luma = sum(yvals) / len(yvals) if yvals else 128.0
    w, h = ff_resolution(src)
    a = audio_stats(src)

    flags = {
        "too_dark": avg_luma < dark_thresh,
        "lowres": w < 1280,
        "silent": a.get("mean_db", -100) < -60,
    }
    # confidence = how sure the measurement itself is (cheap heuristics are
    # medium-confidence; they should never silently decide anything)
    confidence = {
        "too_dark": 0.85 if yvals else 0.3,
        "silent": 0.8 if a else 0.3,
        "lowres": 0.95,
    }
    return {
        "avg_luma": round(avg_luma, 1),
        "resolution": f"{w}x{h}",
        **flags,
        "confidence": confidence,
        "review_required": any(flags.values()),
        "policy": "warnings_not_verdicts",
        **{k: v for k, v in a.items()},
    }
