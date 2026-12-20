"""Build the music bed: normalize tracks, loop with crossfades, trim, fade out.

Looping a short track with a hard cut makes an audible click and restarts the
melody abruptly. Joins are crossfaded (`crossfade` s) when tracks are long
enough, and the bed ends on a fade-out.
"""
from __future__ import annotations

from pathlib import Path

from frameflow.media.probe import run, ff_duration


def plan_sequence(durations: list[float], target: float, crossfade: float
                  ) -> list[int]:
    """Indices of the tracks to chain (repeating in order) to cover `target`."""
    if not durations or min(durations) <= 0:
        raise ValueError("tracks must have a positive duration")
    seq, covered = [], 0.0
    i = 0
    while covered < target or not seq:
        d = durations[i % len(durations)]
        covered += d - (crossfade if seq else 0.0)
        seq.append(i % len(durations))
        i += 1
        if len(seq) > 500:
            raise ValueError("bed would need more than 500 loops")
    return seq


def build_bed(tracks: list[Path], duration_s: float, out_wav,
              crossfade: float = 3.0, fade_out: float = 4.0) -> Path:
    out_wav = Path(out_wav)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_wav.parent / "_bed_tmp"
    tmp.mkdir(exist_ok=True)
    wavs = []
    try:
        for i, f in enumerate(tracks):
            w = tmp / f"{i:02d}.wav"
            run(["ffmpeg", "-y", "-i", str(f), "-ar", "44100", "-ac", "2",
                 "-c:a", "pcm_s16le", str(w)])
            wavs.append(w)
        durs = [ff_duration(w) for w in wavs]
        xf = crossfade if min(durs) > crossfade * 2 else 0.0
        seq = plan_sequence(durs, duration_s, xf)
        inputs = []
        for idx in seq:
            inputs += ["-i", str(wavs[idx])]
        if len(seq) == 1 or xf == 0.0:
            chain = "".join(f"[{k}:a]" for k in range(len(seq))) + \
                f"concat=n={len(seq)}:v=0:a=1[j]"
        else:
            parts, prev = [], "[0:a]"
            for k in range(1, len(seq)):
                parts.append(f"{prev}[{k}:a]acrossfade=d={xf}:c1=tri:c2=tri[j{k}]")
                prev = f"[j{k}]"
            chain = ";".join(parts) + f";{prev}anull[j]"
        fo = min(fade_out, duration_s / 2)
        chain += (f";[j]atrim=0:{duration_s:.3f},asetpts=PTS-STARTPTS,"
                  f"afade=t=out:st={max(0.0, duration_s - fo):.3f}:d={fo:.3f}[out]")
        # pcm only fits .wav; the MCP default name is bed.m4a, so encode AAC there
        codec = ["-c:a", "pcm_s16le"] if out_wav.suffix.lower() == ".wav" \
            else ["-c:a", "aac", "-b:a", "256k"]
        run(["ffmpeg", "-y", *inputs, "-filter_complex", chain, "-map", "[out]",
             *codec, str(out_wav)])
    finally:
        for w in wavs:
            w.unlink(missing_ok=True)
        try:
            tmp.rmdir()
        except OSError:
            pass
    return out_wav
