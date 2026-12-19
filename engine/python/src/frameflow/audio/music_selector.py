"""Pick music tracks for a timeline's mood map."""
from __future__ import annotations

from pathlib import Path

AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}


def available_tracks(music_dir) -> list[dict]:
    d = Path(music_dir)
    return [{"file": str(p), "name": p.stem} for p in sorted(d.iterdir())
            if p.suffix.lower() in AUDIO_EXT]


def pick_for_scene(tracks: list[dict], mood: str) -> dict | None:
    """Naive mood match on filename keywords; the agent decides the real
    mapping — this just narrows the candidates."""
    mood_words = mood.lower().split()
    for t in tracks:
        if any(w in t["name"].lower() for w in mood_words):
            return t
    return None
