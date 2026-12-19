"""Music provider interface — pluggable royalty-free sources.

Providers: user-supplied files (default), direct URL fetch, future:
Free Music Archive / Pixabay / Jamendo once API terms are verified.
"""
from __future__ import annotations

import urllib.request
from pathlib import Path


class MusicProvider:
    name = "base"

    def search(self, query: str, mood: str | None = None,
               genre: str | None = None) -> list[dict]:
        raise NotImplementedError

    def get_track(self, track_id: str) -> dict:
        raise NotImplementedError

    def get_license(self, track_id: str) -> dict:
        raise NotImplementedError

    def download(self, track_id: str, destination) -> Path:
        raise NotImplementedError


class LocalLibrary(MusicProvider):
    """User-supplied files in a folder."""
    name = "local"
    AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}

    def __init__(self, directory):
        self.dir = Path(directory)

    def search(self, query: str = "", mood=None, genre=None) -> list[dict]:
        q = (query or "").lower()
        return [{"id": p.stem, "file": str(p), "license": "user-supplied"}
                for p in sorted(self.dir.iterdir())
                if p.suffix.lower() in self.AUDIO_EXT and q in p.stem.lower()]

    def get_track(self, track_id):
        return self.search(track_id)[0]

    def get_license(self, track_id):
        return {"license": "user-supplied", "verify": True}

    def download(self, track_id, destination):
        src = Path(self.get_track(track_id)["file"])
        dst = Path(destination)
        dst.write_bytes(src.read_bytes())
        return dst


class DirectURL(MusicProvider):
    """Fetch a direct audio URL the agent found (e.g. a Mixkit mp3 link)."""
    name = "direct-url"

    def download(self, url: str, destination) -> Path:
        dst = Path(destination)
        dst.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            dst.write_bytes(r.read())
        return dst

    def get_license(self, track_id):
        return {"license": "verify-on-provider-site",
                "note": "agent must confirm the license before use"}
