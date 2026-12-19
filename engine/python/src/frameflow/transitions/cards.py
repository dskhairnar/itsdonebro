"""Intro / chapter / endcard PNGs — minimal SF Pro or chunky Poppins."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

GOLD = (212, 175, 55, 255)
WHITE = (255, 255, 255, 255)

STYLES = {
    "minimal": {"time": 34, "title": 74, "big": 110, "sub": 36, "tracking": 8},
    "poppins": {"time": 54, "title": 78, "big": 120, "sub": 42, "tracking": 0},
}


def _font(style: str, size: int) -> ImageFont.FreeTypeFont:
    if style == "poppins":
        local = Path(__file__).parents[4] / "fonts" / "Poppins-Bold.ttf"
        if local.exists():
            return ImageFont.truetype(str(local), size)
    return ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", size)


def _spaced(d, xy, text, f, fill, tracking):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking
    return x


def _tracked_w(d, text, f, tracking):
    return sum(d.textlength(c, font=f) + tracking for c in text) - tracking


def chapter_card(out, time_label: str, title: str, style: str = "minimal") -> Path:
    st = STYLES[style]
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x, y = (110, 850) if style == "minimal" else (100, 820)
    d.rectangle([x, y - 14, x + 30, y - 12], fill=GOLD)
    _spaced(d, (x, y), time_label, _font(style, st["time"]), GOLD, st["tracking"])
    d.text((x, y + 58), title, font=_font(style, st["title"]), fill=WHITE)
    out = Path(out)
    im.save(out)
    return out


def full_card(out, big: str, sub: str, style: str = "minimal") -> Path:
    st = STYLES[style]
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    fb, fs = _font(style, st["big"]), _font(style, st["sub"])
    cx, cy = 960, 540
    tw = d.textlength(big, font=fb)
    d.text((cx - tw / 2, cy - 110), big, font=fb, fill=WHITE)
    sw = _tracked_w(d, sub, fs, st["tracking"] or 6)
    _spaced(d, (cx - sw / 2, cy + 60), sub, fs, GOLD, st["tracking"] or 6)
    out = Path(out)
    im.save(out)
    return out
