"""Cut approved ranges into normalized 1080p30 h264 clips.

Non-destructive: reads source footage, writes new files into the project's
clips dir. `flip` is an explicit per-clip decision (rotation tags lie);
`brighten` lifts dark footage; `mute` replaces the audio with silence (private
conversations, wind noise) while keeping an audio stream so concat/xfade still
work; `clean_voice` applies denoise + gentle compression + loudness leveling.
"""
from __future__ import annotations

from pathlib import Path

from frameflow.media.probe import run, ff_duration

FPS = 30

VOICE_CLEAN = ("highpass=f=80,afftdn=nr=9:nf=-45,"
               "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
               "loudnorm=I=-17:TP=-2:LRA=7")


def cut(src, dst, start: float, end: float, flip: bool = False,
        brighten: bool = False, fps: int = FPS, mute: bool = False,
        clean_voice: bool = False) -> float:
    src, dst = Path(src), Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dur = max(0.2, end - start)
    vf = []
    if flip:
        vf.append("hflip,vflip")
    if brighten:
        vf.append("eq=brightness=0.14:gamma=1.35:saturation=1.1")
    # setsar=1: scaling can leave a non-square SAR (e.g. 9328:9333) which makes
    # `concat` refuse to join clips.
    vf += ["scale=1920:1080:force_original_aspect_ratio=decrease",
           "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black", "setsar=1", f"fps={fps}"]
    af = "volume=0" if mute else (VOICE_CLEAN if clean_voice else None)
    cmd = ["ffmpeg", "-y", "-noautorotate", "-ss", f"{start:.3f}", "-i", str(src),
           "-t", f"{dur:.3f}", "-vf", ",".join(vf)]
    if af:
        cmd += ["-af", af]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(dst)]
    run(cmd)
    return ff_duration(dst)
