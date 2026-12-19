"""Project manifest — every session is resumable.

Layout created by create_project:

    <workdir>/<name>/
      project.json        manifest (project.schema.json)
      source/             symlink-free: points at user's footage dir
      transcripts/
      analysis/           media_inventory.json, review_report.json, storyboard.json
      timeline/           draft_NN.json
      assets/music/  assets/thumbnails/
      previews/
      exports/
      logs/

All paths in the manifest are inside the project dir; tools must resolve
and reject paths escaping it.
"""
from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

SUBDIRS = ["transcripts", "analysis", "timeline",
           "assets/music", "assets/thumbnails",
           "previews", "exports", "logs", "clips"]


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def create_project(name: str, source_dir, workdir) -> dict:
    workdir = Path(workdir)
    proj_dir = workdir / _slug(name)
    proj_dir.mkdir(parents=True, exist_ok=True)
    for d in SUBDIRS:
        (proj_dir / d).mkdir(parents=True, exist_ok=True)
    manifest = {
        "project_id": uuid.uuid4().hex[:10],
        "name": name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_dir": str(Path(source_dir).resolve()),
        "status": "created",
        "decisions": [],
        "transcripts_dir": str(proj_dir / "transcripts"),
        "analysis_dir": str(proj_dir / "analysis"),
        "timeline_dir": str(proj_dir / "timeline"),
        "assets_dir": str(proj_dir / "assets"),
        "clips_dir": str(proj_dir / "clips"),
        "previews_dir": str(proj_dir / "previews"),
        "exports_dir": str(proj_dir / "exports"),
        "logs_dir": str(proj_dir / "logs"),
        "project_dir": str(proj_dir),
    }
    (proj_dir / "project.json").write_text(json.dumps(manifest, indent=2))
    return manifest


def load_project(project_dir_or_manifest) -> dict:
    p = Path(project_dir_or_manifest)
    if p.is_dir():
        p = p / "project.json"
    return json.loads(p.read_text())


def save_project(manifest: dict) -> dict:
    p = Path(manifest["project_dir"]) / "project.json"
    p.write_text(json.dumps(manifest, indent=2))
    return manifest


def record_decision(manifest: dict, stage: str, decision,
                    approved: bool = False) -> dict:
    manifest.setdefault("decisions", []).append({
        "stage": stage, "decision": decision, "approved": approved,
        "at": datetime.now(timezone.utc).isoformat()})
    return save_project(manifest)


def safe_join(manifest: dict, *parts) -> Path:
    """Join inside the project dir; reject traversal."""
    base = Path(manifest["project_dir"]).resolve()
    p = base.joinpath(*parts).resolve()
    if not str(p).startswith(str(base) + "/"):
        raise ValueError(f"path escapes project dir: {p}")
    return p
