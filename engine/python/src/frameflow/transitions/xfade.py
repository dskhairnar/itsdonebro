"""xfade/acrossfade chain builder for crossfade transitions.

Any ffmpeg xfade name works. For calm pieces use `fadeblack` (dip through
black) or `dissolve` at 0.8-1.2 s; `fade`/0.4 s suits upbeat vlogs.
"""
from __future__ import annotations


def xfade_chain(durations: list[float], transition: str = "fade",
                dur: float = 0.4) -> tuple[str, str, str]:
    """Build the filter_complex body joining N same-spec inputs.

    Returns (filter_str, video_out_label, audio_out_label).
    """
    chains, v_prev, a_prev, off = [], "[0:v]", "[0:a]", 0.0
    for i in range(1, len(durations)):
        off += durations[i - 1]
        vo, ao = f"[x{i}v]", f"x{i}a"
        chains.append(
            f"{v_prev}[{i}:v]xfade=transition={transition}:duration={dur}:"
            f"offset={off - dur:.3f}[x{i}v];"
            f"{a_prev}[{i}:a]acrossfade=d={dur}[{ao}]"
        )
        v_prev, a_prev, off = vo, f"[{ao}]", off - dur
    return ";".join(chains), v_prev, a_prev
