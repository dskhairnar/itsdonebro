"""Speech-aware music ducking via ffmpeg sidechaincompress.

The dialogue track is the sidechain key: music drops ~8:1 under speech
and swells back in pauses. This is the 'drop the music when talking'
behaviour vlog editors do by hand.
"""
from __future__ import annotations


def duck_filter(music_label: str = "[mu]", voice_label: str = "[0:a]",
                threshold: float = 0.02, ratio: float = 8,
                attack_ms: int = 30, release_ms: int = 500) -> str:
    """Returns filter chain: music_in+voice_in -> ducked music out [mu2]."""
    return (f"{music_label}{voice_label}sidechaincompress="
            f"threshold={threshold}:ratio={ratio}:attack={attack_ms}:"
            f"release={release_ms}:makeup=1[mu2]")


def bed_chain(total_s: float, vol: float = 0.35, duck: bool = True,
              fade_in: float = 2.0, fade_out: float = 4.0) -> str:
    """Full bed chain for a single 'main audio [0:a] + music [1:a]' graph."""
    base = (f"[1:a]volume={vol},afade=t=in:d={fade_in},"
            f"afade=t=out:st={total_s - fade_out:.2f}:d={fade_out}[mu];")
    if duck:
        return base + duck_filter() + \
            ";[0:a][mu2]amix=inputs=2:duration=first:dropout_transition=0[a]"
    return base + "[0:a][mu]amix=inputs=2:duration=first:dropout_transition=0[a]"
