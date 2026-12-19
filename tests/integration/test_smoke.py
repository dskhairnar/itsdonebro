"""Smoke test: inventory + project create + manifest round-trip.

Run from engine/python: pytest ../../tests/integration
Needs a folder with at least one small mp4 (or uses fixture synthesis).
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine/python/src"))

from frameflow.projects import project as P  # noqa: E402
from frameflow.media.probe import inventory  # noqa: E402
from frameflow.media.probe import run  # noqa: E402


@pytest.fixture()
def footage(tmp_path):
    src = tmp_path / "src"
    src.mkdir()
    # synthesize a 2s test clip
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=duration=2:size=640x360:rate=30",
         "-f", "lavfi", "-i", "sine=duration=2", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "-c:a", "aac", str(src / "test.mp4")])
    return src


def test_inventory(footage):
    inv = inventory(footage)
    assert inv["unique_count"] == 1
    assert inv["files"][0]["duration_s"] == pytest.approx(2.0, abs=0.5)


def test_project_lifecycle(footage, tmp_path):
    m = P.create_project("t", footage, tmp_path / "projects")
    assert (Path(m["project_dir"]) / "project.json").exists()
    P.record_decision(m, "brief", {"vibe": "calm"}, approved=True)
    m2 = P.load_project(m["project_dir"])
    assert m2["decisions"][0]["approved"] is True
    with pytest.raises(ValueError):
        P.safe_join(m2, "..", "escape")


def test_cut_and_render(footage, tmp_path):
    from frameflow.editing.clip_cutter import cut
    from frameflow.rendering.preview_renderer import render_preview
    dst = tmp_path / "clips" / "001_test.mov"
    dur = cut(footage / "test.mp4", dst, 0.0, 1.5)
    assert 1.0 < dur < 2.0
    out = tmp_path / "previews" / "p.mp4"
    render_preview([dst], out)
    assert out.exists() and out.stat().st_size > 10_000


def test_music_fetch_requires_and_records_license(tmp_path):
    from frameflow.music.provider import DirectURL, read_license

    src = tmp_path / "tone.wav"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=duration=1", str(src)])
    url = src.as_uri()  # file:// keeps the test offline

    with pytest.raises(ValueError, match="license"):
        DirectURL().download(url, tmp_path / "nolicense.wav")
    assert not (tmp_path / "nolicense.wav").exists()

    out = DirectURL().download(url, tmp_path / "music" / "track.wav", license={
        "license_name": "Example License",
        "license_url": "https://example.com/license",
        "provider": "example",
        "attribution_required": True,
        "attribution_text": "Track by Example",
    })
    lic = read_license(out)
    assert lic["license_name"] == "Example License"
    assert lic["attribution_text"] == "Track by Example"
    assert lic["source_url"] == url and len(lic["sha256"]) == 64

    from frameflow.audio.music_selector import available_tracks
    (tmp_path / "music" / "mine.mp3").write_bytes(b"")
    tracks = {t["name"]: t for t in available_tracks(tmp_path / "music")}
    assert tracks["track"]["license"]["license_name"] == "Example License"
    assert tracks["mine"]["license"]["license_name"] == "user-supplied"


def test_transcribe_skips_clip_without_audio(tmp_path):
    """Video-only files (e.g. some messenger exports) must not crash analysis."""
    from frameflow.transcription.whisper_transcriber import transcribe
    src = tmp_path / "silent.mp4"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=size=160x120:rate=10",
         "-t", "1", "-an", "-pix_fmt", "yuv420p", str(src)])
    out = tmp_path / "t" / "silent.txt"
    assert transcribe(src, out) == []
    assert out.read_text() == ""


def test_cut_rotates_sideways_and_intro_renders(tmp_path):
    """rotate=90/270 is supported, and an intro card renders (filter graph regression)."""
    from PIL import Image
    from frameflow.editing.clip_cutter import cut
    from frameflow.rendering.preview_renderer import render_preview
    src = tmp_path / "side.mp4"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=10",
         "-f", "lavfi", "-i", "sine", "-t", "1", "-pix_fmt", "yuv420p",
         "-c:a", "aac", str(src)])
    a, b = tmp_path / "c" / "a.mov", tmp_path / "c" / "b.mov"
    assert cut(src, a, 0, 1, rotate=90) > 0.5
    assert cut(src, b, 0, 1, rotate=270) > 0.5
    intro = tmp_path / "intro.png"
    Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)).save(intro)
    out = render_preview([a, b], tmp_path / "p" / "preview.mp4", intro_png=intro)
    assert out.exists() and out.stat().st_size > 0
