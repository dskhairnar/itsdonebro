"""Music provider interface — pluggable royalty-free sources.

Providers: user-supplied files (default), direct URL fetch, future:
Free Music Archive / Pixabay / Jamendo once API terms are verified.
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER_AGENT = "itsdonebro-frameflow (+https://github.com/dskhairnar/itsdonebro)"

# Fields recorded for every fetched track. license_name and license_url are
# mandatory: the engine refuses to download music without them, so every
# track in a project can be traced back to the terms it was used under.
REQUIRED_LICENSE_FIELDS = ("license_name", "license_url")


def license_sidecar(audio: Path) -> Path:
    return audio.with_name(audio.name + ".license.json")


def read_license(audio: Path) -> dict | None:
    try:
        return json.loads(license_sidecar(Path(audio)).read_text())
    except (OSError, ValueError):
        return None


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
    """Fetch a direct audio URL the agent found, with its license recorded.

    Licenses are per track, never per website: a site that offers some
    free tracks may restrict others. The caller must supply the license
    name and URL it verified for this specific track.
    """
    name = "direct-url"

    def download(self, url: str, destination, license: dict | None = None) -> Path:
        lic = dict(license or {})
        missing = [k for k in REQUIRED_LICENSE_FIELDS if not lic.get(k)]
        if missing:
            raise ValueError(
                "refusing to fetch music without a verified license: missing "
                + ", ".join(missing)
                + ". Check the specific track's license page first."
            )
        dst = Path(destination)
        dst.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        dst.write_bytes(data)
        record = {
            "track_id": lic.get("track_id") or dst.stem,
            "provider": lic.get("provider") or "unknown",
            "source_url": lic.get("source_url") or url,
            "file_url": url,
            "license_name": lic["license_name"],
            "license_url": lic["license_url"],
            "attribution_required": bool(lic.get("attribution_required", False)),
            "attribution_text": lic.get("attribution_text") or "",
            "sha256": hashlib.sha256(data).hexdigest(),
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
        license_sidecar(dst).write_text(json.dumps(record, indent=2))
        return dst

    def get_license(self, track_id):
        return {"license": "see <file>.license.json",
                "note": "recorded at fetch time; verify before publishing"}
