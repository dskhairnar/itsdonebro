"""Video stream metadata helpers."""
from __future__ import annotations

from .probe import ff_streams


def video_meta(src) -> dict:
    data = ff_streams(src)
    v = next((s for s in data["streams"] if s.get("codec_type") == "video"), {})
    a = next((s for s in data["streams"] if s.get("codec_type") == "audio"), {})
    return {
        "video_codec": v.get("codec_name"),
        "width": v.get("width"), "height": v.get("height"),
        "pixel_format": v.get("pix_fmt"),
        "audio_codec": a.get("codec_name"),
        "audio_rate": a.get("sample_rate"),
        "audio_channels": a.get("channels"),
    }
