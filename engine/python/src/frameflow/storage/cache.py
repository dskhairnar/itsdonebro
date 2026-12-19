"""File-hash + settings-keyed cache so unchanged footage is never reprocessed.

Each analyzer writes results keyed by (file md5, settings hash). Re-running
on an unchanged project is free — only new/changed files cost compute.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def _key(file_md5: str, settings: dict) -> str:
    s = hashlib.md5(json.dumps(settings, sort_keys=True).encode()).hexdigest()[:8]
    return f"{file_md5}:{s}"


class Cache:
    def __init__(self, cache_dir):
        self.dir = Path(cache_dir)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, namespace: str, key: str) -> Path:
        d = self.dir / namespace
        d.mkdir(exist_ok=True)
        safe = key.replace("/", "_").replace(":", "_")
        return d / f"{safe}.json"

    def get(self, namespace: str, file_md5: str, settings: dict):
        p = self._path(namespace, _key(file_md5, settings))
        if p.exists():
            return json.loads(p.read_text())
        return None

    def put(self, namespace: str, file_md5: str, settings: dict, data) -> None:
        self._path(namespace, _key(file_md5, settings)).write_text(
            json.dumps(data, default=str))

    def get_or_compute(self, namespace: str, file_md5: str,
                       settings: dict, fn):
        hit = self.get(namespace, file_md5, settings)
        if hit is not None:
            return hit, True
        data = fn()
        self.put(namespace, file_md5, settings, data)
        return data, False
