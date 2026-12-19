"""Tiny sequential render queue for long jobs (status polling via Progress)."""
from __future__ import annotations

import threading
import uuid
from pathlib import Path

from .progress import Progress

_jobs: dict[str, dict] = {}


def submit(status_dir, fn, *args, **kw) -> str:
    """Run fn(status, *args) in a thread; returns job id for get_status."""
    jid = uuid.uuid4().hex[:8]
    status = Progress(Path(status_dir) / f"render_{jid}.json")
    status.update("queued", 0)

    def _run():
        try:
            status.update("running", 5)
            out = fn(status, *args, **kw)
            _jobs[jid] = {"status": "done", "output": str(out)}
            status.update("done", 100, str(out))
        except Exception as e:  # noqa: BLE001
            _jobs[jid] = {"status": "error", "error": str(e)}
            status.update("error", 100, str(e))

    threading.Thread(target=_run, daemon=True).start()
    return jid


def get_status(status_dir, jid: str) -> dict:
    st = Progress(Path(status_dir) / f"render_{jid}.json").read()
    st.update(_jobs.get(jid, {}))
    return st
