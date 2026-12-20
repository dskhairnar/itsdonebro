"""Cross-platform font lookup for cards and captions.

Cards used to hardcode a macOS-only font, which crashed on Windows and Linux.
`load_font` tries, in order: $FRAMEFLOW_FONT, a bundled Poppins (bold), the
platform's usual UI fonts, then Pillow's built-in font so a render never fails.
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import ImageFont

# (path, ttc index). Order = preference.
_REGULAR = [
    ("/System/Library/Fonts/Avenir Next.ttc", 7),
    ("/System/Library/Fonts/SFNS.ttf", 0),
    ("C:/Windows/Fonts/segoeui.ttf", 0),
    ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
]
_LIGHT = [
    ("/System/Library/Fonts/Avenir Next.ttc", 10),
    ("C:/Windows/Fonts/segoeuil.ttf", 0),
    ("/usr/share/fonts/truetype/noto/NotoSans-Light.ttf", 0),
]
_BOLD = [
    ("/System/Library/Fonts/Avenir Next.ttc", 0),
    ("C:/Windows/Fonts/segoeuib.ttf", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
]
_WEIGHTS = {"regular": _REGULAR, "light": _LIGHT + _REGULAR, "bold": _BOLD + _REGULAR}


def _try(path: str, index: int, size: int):
    if not Path(path).exists():
        return None
    try:
        return ImageFont.truetype(path, size, index=index)
    except OSError:
        return None


def load_font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    env = os.environ.get("FRAMEFLOW_FONT")
    if env:
        f = _try(env, 0, size)
        if f:
            return f
    if weight == "bold":
        bundled = Path(__file__).parents[4] / "fonts" / "Poppins-Bold.ttf"
        f = _try(str(bundled), 0, size)
        if f:
            return f
    for path, idx in _WEIGHTS.get(weight, _REGULAR):
        f = _try(path, idx, size)
        if f:
            return f
    try:
        return ImageFont.load_default(size)  # Pillow >= 10.1
    except TypeError:
        return ImageFont.load_default()
