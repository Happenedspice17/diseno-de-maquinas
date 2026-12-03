"""
AXIS-60 promotional video builder (20.000 s, 1920x1080, 30 fps, H.264 + AAC).

Every output frame is composed in Python/PIL (Ken-Burns crops of the portrait
phone footage, CAD stills, caption cards, crossfades) and piped as raw RGB into
ffmpeg for encoding. Source clips are decoded on demand by ffmpeg (autorotate,
2x lanczos upscale, light colour grade).  No ffmpeg drawtext is used.

Run from anywhere:
    python docs_fuente/video/build_video.py            # full render
    python docs_fuente/video/build_video.py --preview DIR  # also dumps PNG stills to DIR

Requirements: ffmpeg on PATH, Python 3 with Pillow.
Output: entregables/08_Video/AXIS-60_Promo_20s.mp4
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
VID = ROOT / "insumos" / "videos"
IMG = ROOT / "catalog" / "img"
OUT_DIR = ROOT / "entregables" / "08_Video"
OUT = OUT_DIR / "AXIS-60_Promo_20s.mp4"

W, H, FPS = 1920, 1080, 30
TOTAL = 600                       # 20.000 s exactly
XF = 8                            # crossfade length in frames

INK = (22, 25, 29)
INK2 = (38, 43, 50)
ORANGE = (238, 106, 31)
WHITE = (255, 255, 255)
GREY = (176, 182, 190)

FONT_DIR = Path("C:/Windows/Fonts")


def font(name, size, variation=None):
    f = ImageFont.truetype(str(FONT_DIR / name), size)
    if variation:
        f.set_variation_by_name(variation)
    return f


F_HEAD = lambda s: font("bahnschrift.ttf", s, "Bold")
F_HEADC = lambda s: font("bahnschrift.ttf", s, "Bold SemiCondensed")
F_TAG = lambda s: font("bahnschrift.ttf", s, "SemiBold")
F_BODY = lambda s: font("segoeui.ttf", s)
F_BODYB = lambda s: font("segoeuib.ttf", s)


# ----------------------------------------------------------------- helpers
def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def ink_background(w, h, glow_center=None, glow_r=900, glow_col=INK2):
    """Ink background with a soft radial spotlight."""
    bg = Image.new("RGB", (w, h), INK)
    if glow_center is None:
        glow_center = (w // 2, h // 2)
    m = Image.new("L", (w // 4, h // 4), 0)
    d = ImageDraw.Draw(m)
    cx, cy, r = glow_center[0] / 4, glow_center[1] / 4, glow_r / 4
    for i in range(40, 0, -1):
        rr = r * i / 40
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=int(255 * (1 - i / 40) ** 1.2))
    m = m.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
    return Image.composite(Image.new("RGB", (w, h), glow_col), bg, m)


def wrap(text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if fnt.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    lines.append(cur)
    return lines


def text_layer(lines_spec, max_w):
    """Render a caption block. lines_spec: list of (kind, text).
    kinds: tag (orange small caps), head (big white), sub (grey body), chips.
    Returns list of (RGBA image, y offset) so elements can animate separately."""
    items, y = [], 0
    for kind, txt in lines_spec:
        if kind == "tag":
            f = F_TAG(34)
            tw = int(f.getlength(txt)) + 4
            im = Image.new("RGBA", (tw + 70, 50), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rectangle([0, 18, 46, 24], fill=ORANGE)
            d.text((64, 4), txt, font=f, fill=ORANGE)
            items.append((im, y)); y += 66
        elif kind in ("head", "headxl"):
            size = 96 if kind == "head" else 118
            f = F_HEAD(size)
            lines = wrap(txt, f, max_w)
            while len(lines) > 2 or max(f.getlength(l) for l in lines) > max_w:
                size -= 4; f = F_HEAD(size); lines = wrap(txt, f, max_w)
            lh = int(size * 1.08)
            im = Image.new("RGBA", (max_w + 20, lh * len(lines) + 20), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for i, l in enumerate(lines):
                d.text((0, i * lh), l, font=f, fill=WHITE)
            items.append((im, y)); y += lh * len(lines) + 22
        elif kind == "sub":
            f = F_BODY(44)
            lines = wrap(txt, f, max_w)
            lh = 58
            im = Image.new("RGBA", (max_w + 20, lh * len(lines) + 16), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for i, l in enumerate(lines):
                d.text((0, i * lh), l, font=f, fill=GREY)
            items.append((im, y)); y += lh * len(lines) + 18
        elif kind == "chips":
            f = F_BODYB(30)
            chips = txt.split("|")
            x0, yy, rows = 0, 0, []
            boxes = []
            for c in chips:
                cw = int(f.getlength(c)) + 40
                if x0 + cw > max_w:
                    x0 = 0; yy += 62
                boxes.append((x0, yy, cw, c)); x0 += cw + 14
            im = Image.new("RGBA", (max_w + 20, yy + 64), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for bx, by, cw, c in boxes:
                d.rounded_rectangle([bx, by, bx + cw, by + 50], radius=25, outline=ORANGE, width=3)
                d.text((bx + 20, by + 5), c, font=f, fill=WHITE)
            items.append((im, y)); y += yy + 70
    return items, y


def paste_items(canvas, items, x, y, f, start=3, stagger=3, dur=11, slide=32):
    """Animated paste: each element fades/slides in, staggered."""
    for i, (im, dy) in enumerate(items):
        p = ease_out((f - start - i * stagger) / dur)
        if p <= 0:
            continue
        a = im
        if p < 1:
            a = im.copy()
            a.putalpha(a.getchannel("A").point(lambda v: int(v * p)))
        canvas.alpha_composite(a, (int(x), int(y + dy + (1 - p) * slide)))


def wordmark(canvas, x, y, size=34, alpha=255):
    f = F_HEAD(size)
    d = ImageDraw.Draw(canvas)
    d.text((x, y), "AXIS", font=f, fill=WHITE + (alpha,))
    wx = x + f.getlength("AXIS")
    d.text((wx, y), "-60", font=f, fill=ORANGE + (alpha,))


# ----------------------------------------------------------------- sources
class Clip:
    """Streams frames of a portrait clip (decoded 576x1024, upscaled 2x)."""
    SW, SH = 1152, 2048

    def __init__(self, name, t0, nframes):
        self.name, self.t0, self.n = name, t0, nframes
        self.proc, self.last, self.idx = None, None, 0

    def _open(self):
        vf = ("fps=30,scale=1152:2048:flags=lanczos,"
              "eq=contrast=1.06:saturation=1.12:brightness=0.005,unsharp=5:5:0.4")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{self.t0:.3f}", "-i", str(VID / self.name),
               "-frames:v", str(self.n + 2), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def frame(self, k):
        if self.proc is None:
            self._open()
        while self.idx <= k:
            buf = self.proc.stdout.read(self.SW * self.SH * 3)
            if len(buf) < self.SW * self.SH * 3:
                break                                     # hold last frame
            self.last = Image.frombytes("RGB", (self.SW, self.SH), buf)
            self.idx += 1
        return self.last

    def close(self):
        if self.proc:
            self.proc.stdout.close(); self.proc.wait()


def still_from_clip(name, t):
    c = Clip(name, t, 1)
    im = c.frame(0).copy(); c.close()
    return im


def kb_crop(src, rect_a, rect_b, p, size):
    """Ken-Burns: interpolate crop rect (in 576x1024 source coords) and resize."""
    s = src.width / 576.0
    r = [lerp(a, b, p) * s for a, b in zip(rect_a, rect_b)]
    return src.resize(size, Image.BICUBIC, box=(r[0], r[1], r[0] + r[2], r[1] + r[3]))


def rect_for(cx, cy, w, aspect):
    """Rect centred on (cx,cy) with width w and aspect=w/h, clamped to 576x1024."""
    h = w / aspect
    x = min(max(cx - w / 2, 0), 576 - w)
    y = min(max(cy - h / 2, 0), 1024 - h)
    return (x, y, w, h)


def load_cad(name, max_w, max_h):
    im = Image.open(IMG / name).convert("RGBA")
    bb = im.getchannel("A").getbbox()
    if bb:
        im = im.crop(bb)
    k = min(max_w / im.width, max_h / im.height)
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


def shadowed(im, blur=28, off=(0, 24), opacity=150):
    pad = blur * 3
    sh = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: int(v * opacity / 255))
    blk = Image.new("RGBA", im.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.alpha_composite(blk, (pad + off[0], pad + off[1]))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    sh.alpha_composite(im, (pad, pad))
    return sh, pad


def place_scaled(canvas, im, cx, cy, z):
    w, h = int(im.width * z), int(im.height * z)
    r = im.resize((w, h), Image.BICUBIC)
    canvas.alpha_composite(r, (int(cx - w / 2), int(cy - h / 2)))


# ----------------------------------------------------------------- shots
class Shot:
    def __init__(self, n):
        self.n = n

    def render(self, f):  # f: local frame index 0..n-1 -> RGBA 1920x1080
        raise NotImplementedError

    def close(self):
        pass


class PanelShot(Shot):
    """Portrait footage in a vertical panel + caption on an ink side panel."""

    def __init__(self, n, clip, t0, side, pw, rect_a, rect_b, caption, tag_num=None):
        super().__init__(n)
        self.clip = Clip(clip, t0, n)
        self.side, self.pw = side, pw
        self.ra, self.rb = rect_a, rect_b
        tw = W - pw
        self.tx = 0 if side == "right" else pw          # x of the caption area
        self.text_w = tw
        self.bg = ink_background(tw, H, glow_center=(tw // 2, H // 2), glow_r=700)
        margin = 110 if tw > 900 else 80
        self.margin = margin
        self.items, self.block_h = text_layer(caption, tw - 2 * margin)

    def render(self, f):
        p = ease_io(f / max(self.n - 1, 1)) * 0.85 + (f / max(self.n - 1, 1)) * 0.15
        fr = self.clip.frame(f)
        panel = kb_crop(fr, self.ra, self.rb, p, (self.pw, H))
        c = Image.new("RGBA", (W, H), INK + (255,))
        px = W - self.pw if self.side == "right" else 0
        c.paste(panel, (px, 0))
        c.paste(self.bg, (self.tx, 0))
        d = ImageDraw.Draw(c)
        lx = px if self.side == "right" else px + self.pw - 6
        d.rectangle([lx, 0, lx + 5, H], fill=ORANGE)
        y0 = (H - self.block_h) // 2
        paste_items(c, self.items, self.tx + self.margin, y0, f)
        wordmark(c, self.tx + self.margin, 70, 32)
        return c

    def close(self):
        self.clip.close()


class SplitShot(Shot):
    """Key message: drill | insert side by side, headline band at bottom."""

    def __init__(self, n, left, right, head, sub):
        super().__init__(n)
        self.L = Clip(left[0], left[1], n); self.La, self.Lb = left[2], left[3]
        self.R = Clip(right[0], right[1], n); self.Ra, self.Rb = right[2], right[3]
        band = Image.new("RGBA", (W, 460), (0, 0, 0, 0))
        m = Image.linear_gradient("L").resize((W, 460))
        m = m.point(lambda v: int(255 * min(1.0, (v / 255) * 1.6) ** 0.8 * 0.94))
        band.paste(Image.new("RGBA", (W, 460), INK + (255,)), (0, 0), m)
        self.band = band
        fh = F_HEAD(124)
        self.head = Image.new("RGBA", (W, 150), (0, 0, 0, 0))
        ImageDraw.Draw(self.head).text(((W - fh.getlength(head)) / 2, 0), head, font=fh, fill=WHITE)
        fs = F_TAG(50)
        self.sub = Image.new("RGBA", (W, 70), (0, 0, 0, 0))
        ImageDraw.Draw(self.sub).text(((W - fs.getlength(sub)) / 2, 0), sub, font=fs, fill=ORANGE)
        self.chips = []
        for lab in ("DRILL", "INSERT"):
            ft = F_TAG(40)
            tw = int(ft.getlength(lab)) + 56
            im = Image.new("RGBA", (tw, 64), (0, 0, 0, 0))
            dd = ImageDraw.Draw(im)
            dd.rounded_rectangle([0, 0, tw - 1, 63], radius=10, fill=ORANGE + (235,))
            dd.text((28, 7), lab, font=ft, fill=WHITE)
            self.chips.append(im)

    def render(self, f):
        p = f / max(self.n - 1, 1)
        c = Image.new("RGBA", (W, H), INK + (255,))
        c.paste(kb_crop(self.L.frame(f), self.La, self.Lb, p, (957, H)), (0, 0))
        c.paste(kb_crop(self.R.frame(f), self.Ra, self.Rb, p, (957, H)), (963, 0))
        ImageDraw.Draw(c).rectangle([957, 0, 962, H], fill=ORANGE)
        c.alpha_composite(self.band, (0, H - 460))
        paste_items(c, [(self.chips[0], 0)], 60, 60, f, start=2)
        paste_items(c, [(self.chips[1], 0)], 963 + 60, 60, f, start=6)
        paste_items(c, [(self.head, 0), (self.sub, 150)], 0, H - 290, f, start=8, stagger=6)
        return c

    def close(self):
        self.L.close(); self.R.close()


class CadShot(Shot):
    """CAD renders on an ink spotlight with slow push-in + caption."""

    def __init__(self, n, cads, caption, text_side="left", text_w=820, glow=None):
        super().__init__(n)
        # cads: list of (file, box_w, box_h, cx, cy, z0, z1, dx, dy)
        self.cads = []
        for (fn, bw, bh, cx, cy, z0, z1, dx, dy) in cads:
            im, pad = shadowed(load_cad(fn, bw, bh))
            self.cads.append((im, cx, cy, z0, z1, dx, dy))
        self.text_side, self.text_w = text_side, text_w
        img_cx = (text_w + W) // 2 if text_side == "left" else (W - text_w) // 2
        self.bg = ink_background(W, H, glow_center=glow or (img_cx, H // 2), glow_r=760,
                                 glow_col=(48, 54, 62)).convert("RGBA")
        self.tx = 120 if text_side == "left" else W - text_w + 40
        self.items, self.block_h = text_layer(caption, text_w - 160)

    def render(self, f):
        p = ease_io(f / max(self.n - 1, 1)) * 0.6 + (f / max(self.n - 1, 1)) * 0.4
        c = self.bg.copy()
        for (im, cx, cy, z0, z1, dx, dy) in self.cads:
            place_scaled(c, im, cx + dx * p, cy + dy * p, lerp(z0, z1, p))
        paste_items(c, self.items, self.tx, (H - self.block_h) // 2, f)
        wordmark(c, self.tx, 70, 32)
        return c


class TitleShot(Shot):
    def __init__(self, n):
        super().__init__(n)
        self.bg = ink_background(W, H, glow_center=(1380, 560), glow_r=820,
                                 glow_col=(52, 58, 66)).convert("RGBA")
        self.hero, _ = shadowed(load_cad("hero.png", 900, 960))
        f1 = F_HEAD(220)
        t = Image.new("RGBA", (1000, 260), (0, 0, 0, 0))
        d = ImageDraw.Draw(t)
        d.text((0, 0), "AXIS", font=f1, fill=WHITE)
        d.text((f1.getlength("AXIS"), 0), "-60", font=f1, fill=ORANGE)
        self.logo = t
        self.items, _ = text_layer([("sub", "Precision bench press for rotary tools")], 760)
        self.tag, _ = text_layer([("tag", "INTRODUCING")], 700)

    def render(self, f):
        p = f / max(self.n - 1, 1)
        c = self.bg.copy()
        a = ease_out(f / 18)
        place_scaled(c, self.hero, 1390, 560 + (1 - a) * 40, lerp(0.94, 1.04, ease_io(p)))
        paste_items(c, self.tag, 130, 300, f, start=2)
        paste_items(c, [(self.logo, 0)], 120, 370, f, start=6, dur=16, slide=50)
        paste_items(c, self.items, 132, 640, f, start=14)
        return c


class EndShot(Shot):
    def __init__(self, n, still, rect_a, rect_b):
        super().__init__(n)
        self.still = still
        self.ra, self.rb = rect_a, rect_b
        self.pw = 840
        tw = W - self.pw
        self.bg = ink_background(tw, H, glow_center=(tw // 2, 520), glow_r=760, glow_col=(44, 50, 58))
        f1 = F_HEAD(200)
        t = Image.new("RGBA", (1000, 240), (0, 0, 0, 0))
        d = ImageDraw.Draw(t)
        d.text((0, 0), "AXIS", font=f1, fill=WHITE)
        d.text((f1.getlength("AXIS"), 0), "-60", font=f1, fill=ORANGE)
        self.logo = t
        f2 = F_HEAD(80)
        s = Image.new("RGBA", (1000, 100), (0, 0, 0, 0))
        dd = ImageDraw.Draw(s)
        x = 0
        for wd in ("Drill.", "Insert.", "Repeat."):
            dd.text((x, 0), wd, font=f2, fill=ORANGE if wd == "Insert." else WHITE)
            x += f2.getlength(wd + " ")
        self.slogan = s
        f3 = F_BODY(38)
        team = Image.new("RGBA", (1000, 120), (0, 0, 0, 0))
        d3 = ImageDraw.Draw(team)
        d3.text((0, 0), "Team 3  ·  Machine Design", font=F_BODYB(38), fill=WHITE)
        d3.text((0, 54), "Universidad Panamericana", font=f3, fill=GREY)
        self.team = team

    def render(self, f):
        p = f / max(self.n - 1, 1)
        c = Image.new("RGBA", (W, H), INK + (255,))
        c.paste(kb_crop(self.still, self.ra, self.rb, ease_io(p), (self.pw, H)), (0, 0))
        c.paste(self.bg, (self.pw, 0))
        ImageDraw.Draw(c).rectangle([self.pw - 6, 0, self.pw - 1, H], fill=ORANGE)
        x0 = self.pw + 130
        paste_items(c, [(self.logo, 0)], x0 - 8, 250, f, start=4, dur=16, slide=50)
        paste_items(c, [(self.slogan, 0)], x0, 500, f, start=10)
        ImageDraw.Draw(c)
        paste_items(c, [(self.team, 0)], x0, 760, f, start=16)
        if f >= 14:
            a = ease_out((f - 14) / 12)
            ImageDraw.Draw(c).rectangle([x0, 720, x0 + int(120 * a), 725], fill=ORANGE)
        return c


# ----------------------------------------------------------------- timeline
def build_shots():
    A = lambda pw: pw / H                      # panel aspect (w/h)
    shots = [
        # 1. Title (CAD hero)
        TitleShot(60),
        # 2. Complete press drilling (video4)
        PanelShot(70, "video4.mp4", 1.0, "right", 800,
                  rect_for(300, 560, 576, A(800)), rect_for(330, 600, 500, A(800)),
                  [("tag", "DRILL"), ("head", "60 mm ball-guided travel"),
                   ("sub", "Dremel 8250 on an MGN9H linear guide")]),
        # 3. Drilling close-up (video5)
        PanelShot(60, "video5.mp4", 2.4, "left", 960,
                  rect_for(330, 520, 420, A(960)), rect_for(330, 540, 360, A(960)),
                  [("head", "Repeatable depth, hole after hole")]),
        # 4. Transmission (CAD section + pinion)
        CadShot(68, [("mech.png", 900, 900, 1340, 560, 0.96, 1.06, -20, 0),
                     ("gear.png", 330, 330, 1700, 860, 0.95, 1.02, 0, -10)],
                [("tag", "TRANSMISSION"), ("head", "Twin rack & pinion"),
                 ("sub", "2.22\u00d7 force at the handwheel")]),
        # 5. KEY MESSAGE split screen
        SplitShot(74, ("video4.mp4", 5.0, rect_for(330, 600, 520, 957 / H), rect_for(330, 640, 440, 957 / H)),
                  ("video1.mp4", 6.0, rect_for(300, 600, 540, 957 / H), rect_for(300, 620, 470, 957 / H)),
                  "One press, two jobs", "Drill  \u00b7  Heat-set brass inserts"),
        # 6. Soldering-iron head on the press (wide)
        PanelShot(56, "video1.mp4", 0.1, "left", 900,
                  rect_for(250, 560, 560, A(900)), rect_for(240, 600, 480, A(900)),
                  [("tag", "INSERT"), ("head", "Swap in a soldering iron"),
                   ("sub", "Same press, same precision")]),
        # 7. Macro: brass insert going in
        PanelShot(60, "video3.mp4", 33.4, "right", 960,
                  rect_for(300, 600, 500, A(960)), rect_for(310, 640, 400, A(960)),
                  [("head", "Brass inserts, dead square"),
                   ("sub", "Perpendicular every time")]),
        # 8. Ribs, bosses, gussets
        CadShot(50, [("wheel_back.png", 760, 700, 1290, 540, 0.97, 1.05, 0, 0),
                     ("gear.png", 300, 300, 1720, 870, 0.96, 1.02, 0, 0)],
                [("tag", "DESIGN"), ("head", "Ribbed, injection-ready parts"),
                 ("sub", "Ribs \u00b7 bosses \u00b7 gussets")]),
        # 9. DFA + commercial components
        CadShot(56, [("exploded.png", 860, 900, 1360, 540, 0.97, 1.04, 0, 0)],
                [("tag", "DFM / DFA"), ("head", "Off-the-shelf where it counts"),
                 ("chips", "MGN9H guide|Dremel 8250|2020 profile|M3/M4/M5|Brass inserts")]),
        # 10. Cement/sand-filled base (video4 lower part)
        PanelShot(52, "video4.mp4", 9.0, "right", 960,
                  rect_for(300, 760, 560, A(960)), rect_for(300, 780, 470, A(960)),
                  [("tag", "STABILITY"), ("head", "Cement-filled base"),
                   ("sub", "Mass and damping, zero wobble")]),
    ]
    used = sum(s.n for s in shots) - XF * len(shots)        # each later cut overlaps by XF
    end_n = TOTAL - used
    still = still_from_clip("video3.mp4", 22.0)
    shots.append(EndShot(end_n, still, rect_for(300, 520, 576, 840 / H), rect_for(290, 520, 500, 840 / H)))
    return shots


def main():
    preview = "--preview" in sys.argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shots = build_shots()
    starts, t = [], 0
    for i, s in enumerate(shots):
        starts.append(t)
        t += s.n - XF
    total = starts[-1] + shots[-1].n
    assert total == TOTAL, total
    print("shot starts (frames):", list(zip(starts, [s.n for s in shots])))

    enc = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo",
           "-map", "0:v", "-map", "1:a",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
           "-c:v", "libx264", "-preset", "slow", "-crf", "17",
           "-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-g", "30", "-frames:v", str(TOTAL),
           "-c:a", "aac", "-b:a", "128k", "-t", f"{TOTAL / FPS:.3f}",
           "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(enc, stdin=subprocess.PIPE)
    prev_dir = Path(sys.argv[sys.argv.index("--preview") + 1]) if preview else None
    for g in range(TOTAL):
        active = [(i, g - starts[i]) for i in range(len(shots)) if 0 <= g - starts[i] < shots[i].n]
        frames = [(i, shots[i].render(lf).convert("RGB")) for i, lf in active]
        if len(frames) == 1:
            img = frames[0][1]
        else:
            (ia, a), (ib, b) = frames[0], frames[-1]
            k = (g - starts[ib] + 1) / (XF + 1)
            img = Image.blend(a, b, ease_io(k))
        p.stdin.write(img.tobytes())
        # free decoders of finished shots
        for i, s in enumerate(shots):
            if g == starts[i] + s.n - 1:
                s.close()
        if preview and g % 30 == 15:
            prev_dir.mkdir(parents=True, exist_ok=True)
            img.save(prev_dir / f"f{g:03d}.png")
        if g % 60 == 0:
            print(f"frame {g}/{TOTAL}", flush=True)
    p.stdin.close()
    p.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
