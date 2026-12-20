"""Regression tests for behaviours learned from real edits (Day 4 / Day 5)."""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine/python/src"))

from frameflow.media.probe import run, ff_duration, ff_streams  # noqa: E402
from frameflow.editing import snap, silence  # noqa: E402
from frameflow.music.bed import plan_sequence  # noqa: E402


def make_clip(path, secs=3, audio=True):
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"testsrc=duration={secs}:size=640x360:rate=30"]
    if audio:
        cmd += ["-f", "lavfi", "-i", f"sine=frequency=440:duration={secs}"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p"] + (["-c:a", "aac"] if audio else []) + [str(path)]
    run(cmd)


# ---- snap -----------------------------------------------------------------
WORDS = [[1.0, 1.4, "a"], [1.5, 2.0, "b"], [3.0, 3.5, "c"], [3.6, 4.0, "d"], [6.0, 6.4, "e"]]


def test_pauses_need_min_gap():
    assert snap.pauses(WORDS, 0.6) == [(2.0, 3.0), (4.0, 6.0)]


def test_snap_moves_edges_to_sentence_boundaries():
    s, e = snap.snap_range(2.8, 4.2, WORDS, min_gap=0.6, pad=0.4)
    assert s == pytest.approx(2.6)   # 0.4 before the word after the 2.0-3.0 pause
    assert e == pytest.approx(4.4)   # 0.4 after the last word before the 4.0-6.0 pause


def test_snap_leaves_edges_without_a_nearby_pause():
    assert snap.snap_range(0.0, 1.0, [[0.0, 0.3, "x"]], max_shift=2) == (0.0, 1.0)


# ---- silence --------------------------------------------------------------
def test_parse_silencedetect_and_keep():
    log = "silence_start: 2.0\nsilence_end: 3.5 | silence_duration: 1.5\n"
    sil = silence.parse_silencedetect(log)
    assert sil == [(2.0, 3.5)]
    keep = silence.keep_ranges(10.0, sil, pad=0.15)
    assert keep[0][0] == 0.0 and keep[-1][1] == 10.0 and len(keep) == 2


# ---- music bed ------------------------------------------------------------
def test_plan_sequence_covers_target_with_crossfades():
    seq = plan_sequence([60.0], 200.0, 3.0)
    assert 60 * len(seq) - 3 * (len(seq) - 1) >= 200
    assert len(seq) == 4


def test_plan_sequence_rejects_empty_tracks():
    with pytest.raises(ValueError):
        plan_sequence([0.0], 10, 1)


def test_build_bed_loops_and_trims(tmp_path):
    from frameflow.music.bed import build_bed
    t = tmp_path / "t.wav"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=8", str(t)])
    out = build_bed([t], 20.0, tmp_path / "bed.wav", crossfade=1.0, fade_out=2.0)
    assert ff_duration(out) == pytest.approx(20.0, abs=0.3)


# ---- cutter ---------------------------------------------------------------
def test_cut_mute_keeps_an_audio_stream(tmp_path):
    from frameflow.editing.clip_cutter import cut
    src = tmp_path / "s.mp4"
    make_clip(src)
    dst = tmp_path / "m.mov"
    cut(src, dst, 0, 2, mute=True)
    types = [s["codec_type"] for s in ff_streams(dst)["streams"]]
    assert "audio" in types
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(dst), "-af",
                        "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    assert "max_volume: -91" in r.stderr or "max_volume: -inf" in r.stderr


def test_cut_output_has_square_pixels(tmp_path):
    from frameflow.editing.clip_cutter import cut
    src = tmp_path / "s.mp4"
    # source with a non-square SAR (3:2); real footage drifted to 9328:9333
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=duration=3:size=640x360:rate=30",
         "-vf", "setsar=3/2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(src)])
    assert next(x for x in ff_streams(src)["streams"] if x["codec_type"] == "video")["sample_aspect_ratio"] == "3:2"
    dst = tmp_path / "c.mov"
    cut(src, dst, 0, 2)
    v = next(s for s in ff_streams(dst)["streams"] if s["codec_type"] == "video")
    assert v["sample_aspect_ratio"] == "1:1"


def test_plan_passes_mute_and_clean_voice():
    from frameflow.editing.clip_selector import select
    c = select({"blocks": [{"src": "a.mp4", "slug": "x", "ranges": [[0, 1]],
                            "mute": True, "clean_voice": True}]})[0]
    assert c["mute"] and c["clean_voice"]


# ---- fonts ----------------------------------------------------------------
def test_load_font_never_raises(monkeypatch):
    from frameflow import fonts
    monkeypatch.setattr(fonts, "_WEIGHTS", {"regular": [("/nope.ttf", 0)]})
    assert fonts.load_font(40) is not None


# ---- captions -------------------------------------------------------------
def test_emphasis_ignores_punctuation_and_case():
    from frameflow.captions.animated import Caption, GOLD
    c = Caption("I have courage, always.", 0, 2, emph=("Courage",))
    colours = [im.getpixel((int(im.width / 2), int(im.height / 2)))[:3] for im, *_ in c.words]
    assert any(abs(a - b) < 40 for col in colours for a, b in zip(col, GOLD))


def test_render_captioned_end_to_end(tmp_path):
    from frameflow.captions.animated import render_captioned
    src = tmp_path / "s.mp4"
    make_clip(src, secs=3)
    out = render_captioned(src, 0.2, 2.6, [{"text": "Hello quiet world", "start": 0.6,
                                            "end": 1.8, "emph": ["quiet"]}],
                           tmp_path / "o.mp4")
    assert ff_duration(out) == pytest.approx(2.4, abs=0.2)


def test_title_card_has_silent_audio_for_concat(tmp_path):
    from frameflow.captions.animated import render_title_card
    out = render_title_card(tmp_path / "t.mp4", [{"text": "DAY 5", "y": 400, "size": 120,
                                                   "weight": "light", "spacing": 20}], dur=1.0)
    types = [s["codec_type"] for s in ff_streams(out)["streams"]]
    assert "audio" in types and "video" in types


# ---- export validation ----------------------------------------------------
def test_validate_flags_wrong_resolution_and_missing_audio(tmp_path):
    from frameflow.rendering.export_validator import validate
    p = tmp_path / "v.mp4"
    make_clip(p, audio=False)
    r = validate(p)
    assert not r["valid"]
    assert any("resolution" in x for x in r["problems"])
    assert any("no audio" in x for x in r["problems"])


def test_validate_accepts_a_clean_file(tmp_path):
    from frameflow.rendering.export_validator import validate
    p = tmp_path / "ok.mp4"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=duration=3:size=1920x1080:rate=30",
         "-f", "lavfi", "-i", "sine=frequency=300:duration=3", "-af", "volume=0.1",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(p)])
    r = validate(p, expected_duration=3.0, target_lufs=-30, tolerance_lufs=12)
    assert r["valid"], r["problems"]
