"""Local transcription via faster-whisper.

Decodes WAV through stdlib `wave` + numpy — deliberately avoids PyAV,
which breaks on newer Python (av.open metadata_errors TypeError).

Profiles
--------
default  Voice-activity filter on, context carried between segments. Fast and
         right for clean single-language speech.
mixed    For code-switched speech (e.g. Hindi + English). VAD off and no
         context carry-over. The default profile on such audio was seen to drop
         or translate the non-English half and loop on phrases ("I keep the
         courage" x3). Pair with model large-v3 and an explicit language.
"""
from __future__ import annotations

import json
import wave
from pathlib import Path

from frameflow.media.probe import ff_streams, run

PROFILES = {
    "default": {"vad_filter": True, "condition_on_previous_text": True},
    "mixed": {"vad_filter": False, "condition_on_previous_text": False},
}


def _load_wav(path: Path):
    import numpy as np
    with wave.open(str(path), "rb") as w:
        n, ch = w.getnframes(), w.getnchannels()
        data = np.frombuffer(w.readframes(n), dtype=np.int16)
        if ch > 1:
            data = data.reshape(-1, ch).mean(axis=1)
        return (data / 32768.0).astype("float32")


def has_audio(src) -> bool:
    return any(s.get("codec_type") == "audio"
               for s in ff_streams(src).get("streams", []))


def transcribe(src, out_txt, model_size: str = "small",
               language: str | None = None, profile: str = "default",
               words: bool = False,
               window: tuple[float, float] | None = None) -> list[dict]:
    """Transcribe one media file -> [{start,end,text[,words]}] + .txt file.

    words=True adds per-word [start,end,word] and writes <out>.words.json,
    which `editing.snap` uses to cut on pauses. window=(a,b) transcribes only
    that span of the source; times stay in source seconds.
    """
    src, out_txt = Path(src), Path(out_txt)
    out_txt.parent.mkdir(parents=True, exist_ok=True)
    if profile not in PROFILES:
        raise ValueError(f"profile must be one of {sorted(PROFILES)}")

    # Clips with no audio track (screen recordings, some messenger exports)
    # have nothing to transcribe; ffmpeg's audio extraction would fail on them.
    if not has_audio(src):
        out_txt.write_text("")
        return []

    try:
        from faster_whisper import WhisperModel
    except ImportError as e:
        raise RuntimeError(
            "pip install 'frameflow[transcribe]' for local transcription") from e

    wav = out_txt.with_suffix(".wav")
    cmd = ["ffmpeg", "-y"]
    offset = 0.0
    if window:
        offset = float(window[0])
        cmd += ["-ss", f"{window[0]:.3f}", "-t", f"{window[1] - window[0]:.3f}"]
    run(cmd + ["-i", str(src), "-vn", "-ac", "1", "-ar", "16000", str(wav)])

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segs, _info = model.transcribe(_load_wav(wav), language=language,
                                   word_timestamps=words, beam_size=5,
                                   **PROFILES[profile])
    rows = []
    for s in segs:
        row = {"start": s.start + offset, "end": s.end + offset, "text": s.text}
        if words:
            row["words"] = [[w.start + offset, w.end + offset, w.word]
                            for w in (s.words or [])]
        rows.append(row)
    with open(out_txt, "w") as fh:
        for s in rows:
            fh.write(f"[{s['start']:7.1f} - {s['end']:7.1f}] {s['text']}\n")
    if words:
        out_txt.with_suffix(".words.json").write_text(
            json.dumps(rows, ensure_ascii=False))
    wav.unlink(missing_ok=True)
    return rows
