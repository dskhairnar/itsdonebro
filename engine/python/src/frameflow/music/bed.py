"""Build the music bed: normalize tracks to wav, concat, loop/trim."""
from __future__ import annotations

import math
from pathlib import Path

from frameflow.media.probe import run, ff_duration


def build_bed(tracks: list[Path], duration_s: float, out_wav) -> Path:
    out_wav = Path(out_wav)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_wav.parent / "_bed_tmp"
    tmp.mkdir(exist_ok=True)
    wavs = []
    for i, f in enumerate(tracks):
        w = tmp / f"{i:02d}.wav"
        run(["ffmpeg", "-y", "-i", str(f), "-ar", "44100", "-ac", "2",
             "-c:a", "pcm_s16le", str(w)])
        wavs.append(w)
    total = sum(ff_duration(w) for w in wavs) or duration_s
    loops = max(1, math.ceil(duration_s / total))
    lst = tmp / "list.txt"
    lst.write_text("\n".join(f"file '{w}'" for w in wavs * loops) + "\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
         "-t", f"{duration_s:.3f}", "-c", "copy", str(out_wav)])
    for w in wavs:
        w.unlink(missing_ok=True)
    lst.unlink(missing_ok=True)
    tmp.rmdir()
    return out_wav
