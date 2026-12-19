"""Local transcription via faster-whisper.

Decodes WAV through stdlib `wave` + numpy — deliberately avoids PyAV,
which breaks on newer Python (av.open metadata_errors TypeError).
"""
from __future__ import annotations

import wave
from pathlib import Path

from frameflow.media.probe import ff_streams, run


def _load_wav(path: Path):
    import numpy as np
    with wave.open(str(path), "rb") as w:
        n, ch = w.getnframes(), w.getnchannels()
        data = np.frombuffer(w.readframes(n), dtype=np.int16)
        if ch > 1:
            data = data.reshape(-1, ch).mean(axis=1)
        return (data / 32768.0).astype("float32")


def transcribe(src, out_txt, model_size: str = "small",
               language: str | None = None) -> list[dict]:
    """Transcribe one media file -> [[start,end,text], ...] + .txt file."""
    src, out_txt = Path(src), Path(out_txt)
    out_txt.parent.mkdir(parents=True, exist_ok=True)

    # Clips with no audio track (screen recordings, some messenger exports)
    # have nothing to transcribe; ffmpeg's audio extraction would fail on them.
    if not any(s.get("codec_type") == "audio"
               for s in ff_streams(src).get("streams", [])):
        out_txt.write_text("")
        return []

    try:
        from faster_whisper import WhisperModel
    except ImportError as e:
        raise RuntimeError(
            "pip install 'frameflow[transcribe]' for local transcription") from e

    wav = out_txt.with_suffix(".wav")
    run(["ffmpeg", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", str(wav)])

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segs, info = model.transcribe(_load_wav(wav), vad_filter=True,
                                  language=language)
    rows = [{"start": s.start, "end": s.end, "text": s.text} for s in segs]
    with open(out_txt, "w") as fh:
        for s in rows:
            fh.write(f"[{s['start']:7.1f} - {s['end']:7.1f}] {s['text']}\n")
    return rows
