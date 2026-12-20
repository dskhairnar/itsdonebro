"""Word-by-word animated captions + animated title cards.

ffmpeg builds often lack `drawtext`, so text is drawn with Pillow and piped as
raw RGBA frames into an ffmpeg `overlay`. Captions are for *key lines only*:
each word eases in (fade + small rise) as it is spoken, chosen words glow gold,
a thin accent line grows above, and a soft gradient keeps text readable on any
footage. All times in a spec are source-clip seconds.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from frameflow.fonts import load_font

FPS = 30
W, H = 1920, 1080
BAND_Y, BAND_H = 620, 460
GOLD = (255, 224, 168)

# Gentle, natural grade: slightly lifted blacks, softened highlights, light
# bloom. (A blue shadow tint was tried and turned cream walls lavender — avoid.)
GRADES = {
    "none": "null",
    "warm": ("eq=contrast=1.04:saturation=0.95:brightness=-0.03,"
             "curves=all='0/0 0.5/0.49 0.85/0.81 1/0.94',vignette=PI/6.5"),
}
VOICE = ("highpass=f=80,afftdn=nr=9:nf=-45,equalizer=f=220:t=q:w=1:g=1.5,"
         "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,"
         "loudnorm=I=-17:TP=-2:LRA=7,aresample=48000,aformat=channel_layouts=stereo")


def ease(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def norm(tok: str) -> str:
    """Compare words ignoring punctuation and case ('courage,' == 'Courage')."""
    return tok.strip(".,!?;:—-'\"").lower()


class Caption:
    """One caption block. t0/t1 = when the words are spoken (clip seconds)."""

    def __init__(self, text: str, t0: float, t1: float, emph=(), size: int = 60,
                 hold: float = 1.0, weight: str = "regular"):
        self.t0, self.t1 = t0, t1
        font = load_font(size, weight)
        d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        toks = text.split()
        lens = [max(2, len(t)) for t in toks]
        total = sum(lens)
        space = d.textlength(" ", font=font)
        lines: list[list[int]] = [[]]
        width = 0.0
        for i, t in enumerate(toks):
            tl = d.textlength(t, font=font)
            if lines[-1] and width + space + tl > 1560:
                lines.append([])
                width = 0.0
            lines[-1].append(i)
            width += tl + space
        lh = int(size * 1.38)
        y0 = BAND_H - 110 - lh * len(lines)
        em = {norm(e) for e in emph}
        self.words = []
        for li, line in enumerate(lines):
            wt = sum(d.textlength(toks[i], font=font) for i in line) + space * (len(line) - 1)
            x = (W - wt) / 2
            for i in line:
                tw = d.textlength(toks[i], font=font)
                at = t0 + (t1 - t0) * (sum(lens[:i]) / total)
                col = GOLD if norm(toks[i]) in em else (255, 255, 255)
                im = Image.new("RGBA", (int(tw) + 40, lh + 40), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((22, 23), toks[i], font=font, fill=(0, 0, 0, 170))
                im = im.filter(ImageFilter.GaussianBlur(4))
                ImageDraw.Draw(im).text((20, 20), toks[i], font=font, fill=col + (255,))
                self.words.append((im, x - 20, y0 + li * lh - 20, at))
                x += tw + space
        self.fade_start = t1 + hold
        self.end = self.fade_start + 0.8
        self.line_y = y0 - 26
        self.start = t0 - 0.05

    def level(self, t: float) -> float:
        return 1.0 if t < self.fade_start else 1 - ease((t - self.fade_start) / 0.8)

    def blit(self, canvas: Image.Image, t: float) -> None:
        out = self.level(t)
        for im, x, y, at in self.words:
            a = ease((t - at) / 0.55)
            if a <= 0:
                continue
            layer = im
            k = a * out
            if k < 0.999:
                layer = im.copy()
                layer.putalpha(layer.getchannel("A").point(lambda v, k=k: int(v * k)))
            canvas.alpha_composite(layer, (int(x), int(y + 14 * (1 - a))))
        lw = int(150 * ease((t - self.t0) / 0.8) * out)
        if lw > 1:
            ImageDraw.Draw(canvas).rectangle(
                [W // 2 - lw // 2, self.line_y, W // 2 + lw // 2, self.line_y + 2],
                fill=GOLD + (int(220 * out),))


_GRAD = None


def _gradient() -> Image.Image:
    global _GRAD
    if _GRAD is None:
        g = Image.new("L", (1, BAND_H))
        g.putdata([int(150 * ((y / BAND_H) ** 1.6)) for y in range(BAND_H)])
        _GRAD = g.resize((W, BAND_H))
    return _GRAD


def band_frame(caps: list[Caption], t: float) -> Image.Image | None:
    cur = [c for c in caps if c.start <= t <= c.end]
    if not cur:
        return None
    k = min(cur[0].level(t), ease((t - cur[0].start) / 0.5))
    g = Image.new("RGBA", (W, BAND_H), (0, 0, 0, 0))
    g.putalpha(_gradient().point(lambda v, k=k: int(v * k)))
    for c in cur:
        c.blit(g, t)
    return g


def _pipe(cmd: list[str], frames) -> None:
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for fb in frames:
            p.stdin.write(fb)
    except BrokenPipeError:
        pass
    try:
        p.stdin.close()
    except Exception:
        pass
    err = p.stderr.read().decode()
    if p.wait():
        raise RuntimeError("ffmpeg failed: " + err[-800:])


def render_captioned(src, start: float, end: float, captions: list[dict], out,
                     grade: str = "warm", push_in: bool = True,
                     clean_voice: bool = True, mute: bool = False,
                     tail_fade: float = 0.35, size: int = 60) -> Path:
    """Cut src[start:end], grade it, add a slow push-in, animate the captions.

    captions: [{"text","start","end","emph":[...],"hold":1.0}] in source seconds.
    """
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    dur = end - start
    caps = [Caption(c["text"], c["start"] - start, c["end"] - start,
                    emph=c.get("emph", ()), hold=c.get("hold", 1.0), size=size)
            for c in captions]
    zoom = (f"scale=3840:2160:flags=bicubic,zoompan=z='1+0.00009*on':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
            if push_in else f"scale={W}:{H}")
    glow = "" if grade == "none" else (
        ",split[a][b];[b]gblur=sigma=22[bl];[a][bl]blend=all_mode=screen:all_opacity=0.08")
    vgraph = (f"[0:v]fps={FPS},{zoom},setsar=1,{GRADES[grade]}{glow},format=yuv420p[g];"
              f"[1:v]format=rgba[cap];[g][cap]overlay=0:{BAND_Y}:format=auto:eof_action=pass[v]")
    if mute:
        af = "volume=0"
    else:
        af = VOICE if clean_voice else "aresample=48000,aformat=channel_layouts=stereo"
    agraph = f"[0:a]{af},afade=t=in:d=0.25,afade=t=out:st={max(0, dur - tail_fade):.2f}:d={tail_fade}[a]"
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}",
           "-i", str(src), "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{BAND_H}",
           "-r", str(FPS), "-i", "pipe:0", "-filter_complex", vgraph + ";" + agraph,
           "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}", "-r", str(FPS),
           "-c:v", "libx264", "-preset", "medium", "-crf", "16",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(out)]
    blank = bytes(W * BAND_H * 4)

    def frames():
        # exactly the frames ffmpeg consumes (+1s slack) so the pipe never stalls
        for i in range(int(round(dur * FPS)) + FPS):
            fr = band_frame(caps, i / FPS)
            yield blank if fr is None else fr.tobytes()
    _pipe(cmd, frames())
    return out


def _tracked_x(d, text, font, sp, cx=W / 2):
    total = sum(d.textlength(c, font=font) + sp for c in text) - sp
    x, xs = cx - total / 2, []
    for c in text:
        xs.append(x)
        x += d.textlength(c, font=font) + sp
    return xs


def render_title_card(out, lines: list[dict], dur: float = 7.0) -> Path:
    """Animated card on a soft dark gradient, with silent audio so it concats.

    lines: [{"text","y","size","weight":"light|regular|bold","spacing":0,
             "t_in":0.7,"stagger":0.1,"fade":0.9,"drift":0,"color":[r,g,b],
             "t_out":null}] — letters fade in one by one. Optional
    {"rule": {"y":700,"w":170,"t_in":2.3}} entries draw the gold accent line.
    """
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    col = Image.new("RGB", (1, H))
    col.putdata([(int(16 + 14 * (1 - abs(y - H / 2) / (H / 2))),
                  int(15 + 11 * (1 - abs(y - H / 2) / (H / 2))),
                  int(17 + 8 * (1 - abs(y - H / 2) / (H / 2)))) for y in range(H)])
    base = col.resize((W, H)).convert("RGBA")
    d0 = ImageDraw.Draw(base)
    prepared = []
    for ln in lines:
        if "rule" in ln:
            prepared.append(("rule", ln["rule"]))
            continue
        f = load_font(ln.get("size", 40), ln.get("weight", "regular"))
        sp = ln.get("spacing", 0)
        prepared.append(("text", ln, f, list(zip(ln["text"], _tracked_x(d0, ln["text"], f, sp)))))

    def frames():
        for i in range(int(dur * FPS)):
            t = i / FPS
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for item in prepared:
                if item[0] == "rule":
                    r = item[1]
                    lw = int(r.get("w", 170) * ease((t - r.get("t_in", 1.0)) / 1.0))
                    if lw > 1:
                        d.rectangle([W // 2 - lw // 2, r["y"], W // 2 + lw // 2, r["y"] + 2],
                                    fill=GOLD + (220,))
                    continue
                _, ln, f, chars = item
                for k, (ch, x) in enumerate(chars):
                    st = ln.get("t_in", 0.7) + k * ln.get("stagger", 0.0)
                    fd = ln.get("fade", 0.9)
                    a = ease((t - st) / fd)
                    if ln.get("t_out") is not None:
                        a *= 1 - ease((t - ln["t_out"]) / 0.8)
                    if a <= 0.003:
                        continue
                    dy = ln.get("drift", 0) * (1 - ease((t - st) / fd))
                    c = tuple(ln.get("color", (255, 255, 255)))
                    d.text((x, ln["y"] + dy), ch, font=f, fill=c + (int(255 * a),))
            yield Image.alpha_composite(base, lay).convert("RGB").tobytes()
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
           "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
           "-t", str(dur), "-c:v", "libx264", "-preset", "medium", "-crf", "16",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", str(out)]
    _pipe(cmd, frames())
    return out
