"""Render preview mp4: concat + baked cards + optional xfade + ducked music."""
from __future__ import annotations

import json
from pathlib import Path

from frameflow.media.probe import run, ff_duration
from frameflow.audio.ducking import bed_chain
from frameflow.transitions.xfade import xfade_chain

CARD_SECS = 3.8


def _bake_card(clip: Path, card_png: Path, dst: Path,
               start: float = 0.4) -> None:
    run(["ffmpeg", "-y", "-i", str(clip), "-loop", "1", "-i", str(card_png),
         "-filter_complex",
         f"[0:v][1:v]overlay=0:0:format=auto:"
         f"enable='between(t,{start},{start + CARD_SECS})'[v]",
         "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
         "-movflags", "+faststart", "-t", f"{ff_duration(clip):.3f}", str(dst)])


def render_preview(clip_paths: list[Path], out_mp4,
                   cards: dict[str, str] | None = None,
                   intro_png=None, music=None, music_vol: float = 0.35,
                   duck: bool = True, transition: str = "none",
                   xfade_dur: float = 0.4, status=None) -> Path:
    out_mp4 = Path(out_mp4)
    workdir = out_mp4.parent / "_labeled"
    workdir.mkdir(parents=True, exist_ok=True)
    cards = cards or {}

    # bake cards
    baked = []
    for i, c in enumerate(clip_paths):
        c = Path(c)
        dst = workdir / c.name
        card = cards.get(c.name)
        if i == 0 and intro_png and Path(intro_png).exists():
            extra = cards.get(c.name)
            inputs = ["-i", str(c), "-loop", "1", "-i", str(intro_png)]
            fc = "[0:v][1:v]overlay=0:0:format=auto:enable='between(t,0.3,4.1)'[v1]"
            n = 2
            if extra:
                inputs += ["-loop", "1", "-i", str(extra)]
                fc += (f";[v1][2:v]overlay=0:0:format=auto:"
                       f"enable='between(t,4.4,8.2)'[v]")
                fc_out = "[v]"
            else:
                fc_out = "[v1]"
            run(["ffmpeg", "-y", *inputs, "-filter_complex", fc + ";" + fc_out + "[v]",
                 "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset",
                 "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                 "-movflags", "+faststart", "-t", f"{ff_duration(c):.3f}", str(dst)])
        elif card:
            _bake_card(c, Path(card), dst)
        elif not dst.exists():
            dst.symlink_to(c)
        baked.append(dst)
        if status:
            status.update("cards", (i + 1) / len(clip_paths) * 30, c.name)

    total = sum(ff_duration(c) for c in baked)

    if transition != "none":
        inputs = []
        for c in baked:
            inputs += ["-i", str(c)]
        durs = [ff_duration(c) for c in baked]
        chain, v_prev, a_prev = xfade_chain(durs, transition, xfade_dur)
        if music:
            inputs += ["-i", str(music)]
            mi = len(baked)
            chain += ";" + (f"[{mi}:a]volume={music_vol},afade=t=in:d=2,"
                            f"afade=t=out:st={total - 4:.2f}:d=4[mu];"
                            + (f"[mu]{a_prev}sidechaincompress=threshold=0.02:ratio=8:"
                               f"attack=30:release=500:makeup=1[mu2];"
                               f"{a_prev}[mu2]amix=inputs=2:duration=first[af]"
                               if duck else
                               f"{a_prev}[mu]amix=inputs=2:duration=first[af]"))
            a_out = "[af]"
        else:
            a_out = a_prev
        run(["ffmpeg", "-y", *inputs, "-filter_complex", chain,
             "-map", v_prev, "-map", a_out, "-c:v", "libx264", "-preset",
             "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
             "-b:a", "192k", "-movflags", "+faststart", str(out_mp4)])
    else:
        concat = workdir / "concat.txt"
        concat.write_text("".join(f"file '{c}'\n" for c in baked))
        inputs = ["-f", "concat", "-safe", "0", "-i", str(concat)]
        if music:
            inputs += ["-i", str(music)]
            run(["ffmpeg", "-y", *inputs, "-filter_complex",
                 bed_chain(total, music_vol, duck),
                 "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                 str(out_mp4)])
        else:
            run(["ffmpeg", "-y", *inputs, "-c", "copy",
                 "-movflags", "+faststart", str(out_mp4)])
    if status:
        status.update("done", 100, str(out_mp4))
    return out_mp4
