"""Candidate highlight extraction — mechanical hints only, agent decides.

A candidate is a timestamp range with a *mechanical* reason (speech density,
scene boundary nearby). Whether it's a good STORY beat is the agent's call —
see docs/architecture.md 'two quality standards'.
"""
from __future__ import annotations


def speech_candidates(segments: list[dict], min_speech_s: float = 8.0,
                      merge_gap_s: float = 4.0) -> list[dict]:
    """Merge transcript segments into speech-dense ranges."""
    if not segments:
        return []
    spans, cur = [], None
    for s in segments:
        if s["start"] < 0:
            continue
        if cur and s["start"] - cur["end"] <= merge_gap_s:
            cur["end"] = s["end"]
            cur["text"] += " " + s["text"]
        else:
            if cur:
                spans.append(cur)
            cur = {"start": s["start"], "end": s["end"], "text": s["text"]}
    if cur:
        spans.append(cur)
    return [{"start": sp["start"], "end": sp["end"],
            "duration_s": round(sp["end"] - sp["start"], 1),
            "reason": "continuous speech",
            "preview_text": sp["text"][:120]}
            for sp in spans if sp["end"] - sp["start"] >= min_speech_s]
