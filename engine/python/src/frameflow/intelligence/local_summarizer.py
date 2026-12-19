"""Optional Ollama-backed local summaries — zero agent tokens.

Runs only if `ollama` is installed and a model is pulled; otherwise returns
extractive summaries (first sentences) as the fallback. This is the Level-2
'speech_summary' field — the agent can always request the raw excerpt.
"""
from __future__ import annotations

import shutil
import subprocess


def _ollama_available() -> bool:
    return shutil.which("ollama") is not None


def summarize_extractive(segments: list[dict], max_chars: int = 240) -> str:
    text = " ".join(s["text"].strip() for s in segments if s["start"] >= 0)
    return text[:max_chars].strip()


def summarize(segments: list[dict], model: str = "qwen2.5:3b") -> dict:
    text = " ".join(s["text"].strip() for s in segments if s["start"] >= 0)
    if not text:
        return {"summary": "", "method": "none", "confidence": 0.0}
    if _ollama_available():
        try:
            p = subprocess.run(
                ["ollama", "run", model,
                 f"Summarize in one sentence what the speaker talks about: {text[:3000]}"],
                capture_output=True, text=True, timeout=120)
            if p.returncode == 0 and p.stdout.strip():
                return {"summary": p.stdout.strip(), "method": f"ollama:{model}",
                        "confidence": 0.7}
        except Exception:
            pass
    return {"summary": summarize_extractive(segments),
            "method": "extractive", "confidence": 0.4}
