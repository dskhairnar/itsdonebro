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
