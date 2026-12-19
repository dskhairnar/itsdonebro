"""Audio/video sync check: compare stream durations."""
from __future__ import annotations

from frameflow.media.probe import ff_streams


def check_sync(src) -> dict:
    d = ff_streams(src)["streams"]
    v = next((s for s in d if s["codec_type"] == "video"), {})
    a = next((s for s in d if s["codec_type"] == "audio"), {})
    vd, ad = float(v.get("duration", 0)), float(a.get("duration", 0))
    return {"video_s": vd, "audio_s": ad, "drift_s": round(vd - ad, 3)}
