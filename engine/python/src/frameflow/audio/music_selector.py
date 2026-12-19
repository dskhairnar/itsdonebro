"""Pick music tracks for a timeline's mood map."""
from __future__ import annotations

from pathlib import Path

AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}


def available_tracks(music_dir) -> list[dict]:
    """Audio files in a folder, with their recorded license if one exists.

    Tracks without a .license.json sidecar are user-supplied: the user is
    responsible for their rights, and the agent should confirm before use.
    """
    from frameflow.music.provider import read_license

    d = Path(music_dir)
    out = []
    for p in sorted(d.iterdir()):
        if p.suffix.lower() not in AUDIO_EXT:
            continue
        lic = read_license(p)
        out.append({
            "file": str(p),
            "name": p.stem,
            "license": lic or {"license_name": "user-supplied", "verify_with_user": True},
        })
    return out


def pick_for_scene(tracks: list[dict], mood: str) -> dict | None:
    """Naive mood match on filename keywords; the agent decides the real
    mapping — this just narrows the candidates."""
    mood_words = mood.lower().split()
    for t in tracks:
        if any(w in t["name"].lower() for w in mood_words):
            return t
    return None
