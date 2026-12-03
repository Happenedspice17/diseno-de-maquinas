"""Imágenes del manual detallado: render (three.js) + etiquetas y flechas proyectadas con PIL."""
import json, os, glob, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

R = "/home/claude/prensa/out/_r"
OUTD = "/home/claude/prensa/manual/img2"
os.makedirs(OUTD, exist_ok=True)
W, H = 1200, 900
COL = {"cabezal": "#5b7a99", "tapa_lat": "#4d6b8a", "placa_carro": "#7f97b3", "pinon": "#2f9e5b", "cremallera": "#e0582a",
       "deslizador": "#c8743a", "dedo": "#8a4a1f", "eje": "#3a3a48", "collarin": "#8c8c8c", "volante": "#c9a227", "perilla": "#262626",
       "socket": "#6f9a80", "bloque": "#f2c442", "balero": "#b8b8c4", "separador": "#2f7f4a", "REF_perfil": "#8a8a8a",
       "REF_carro": "#202533", "REF_riel": "#111111", "montaje": "#3d6fa8", "buje": "#d8c24a", "REF_dremel": "#d9d9d9", "REF_resortes": "#cc2222"}
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
FONT_S = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)

def col(k):
    for p, v in COL.items():
        if k.startswith(p): return v
    return "#999999"

def parts(only=None, hl=None, t=None, folder="arriba", base=False, ghost=0.15, hide=()):
    P = []
    for f in sorted(glob.glob(f"{R}/{folder}/*.stl")):
        k = os.path.basename(f)[:-4]
        if only is not None and not any(k.startswith(o) for o in only): continue
        if any(k.startswith(h) for h in hide): continue
        p = {"f": f.replace("/home/claude", ""), "c": col(k)}
        if k.startswith("REF_dremel"): p.update(o=0.35, e=False)
        if k.startswith("REF_resortes"): p.update(o=0.9)
        if hl is not None and not any(k.startswith(h) for h in hl):
            p["o"] = ghost; p["e"] = False; p["c"] = "#9aa4ae"
        if t:
            for pre, d in t.items():
                if k.startswith(pre): p["t"] = list(d)
        P.append(p)
    if base: P.append({"f": "/ref/s00.stl", "c": "#b9a57a"})
    return P

def proj(p, cam, tgt, fov):
    cam, tgt, p = map(lambda v: np.array(v, float), (cam, tgt, p))
    f = tgt - cam; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = p - cam
    xc, yc, zc = d @ r, d @ u, d @ f
    th = math.tan(math.radians(fov) / 2)
    nx, ny = xc / (zc * th * W / H), yc / (zc * th)
    return ((nx + 1) / 2 * W, (1 - ny) / 2 * H)

def arrow(dr, a, b, color, w=5):
    dr.line([a, b], fill=color, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (1, -1):
        dr.line([b, (b[0] - 22 * math.cos(ang + s * 0.45), b[1] - 22 * math.sin(ang + s * 0.45))], fill=color, width=w)

def annotate(png, job):
    im = Image.open(png).convert("RGB")
    dr = ImageDraw.Draw(im)
    cam, tgt, fov = job["cam"], job["tgt"], job.get("fov", 30)
    for a3, b3 in job.get("arrows", []):
        arrow(dr, proj(a3, cam, tgt, fov), proj(b3, cam, tgt, fov), "#d4202a")
    for lab in job.get("labels", []):
        txt, p3 = lab[0], lab[1]
        dx, dy = (lab[2] if len(lab) > 2 else (0, -80))
        x, y = proj(p3, cam, tgt, fov)
        if not txt:
            dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill="#d4202a", outline="white", width=2); continue
        lx, ly = x + dx, y + dy
        lines = txt.split("\n")
        tw = max(dr.textlength(l, font=FONT_S) for l in lines) + 16
        th = 31 * len(lines) + 10
        bx0 = lx - tw / 2; by0 = ly - th / 2
        bx0 = min(max(bx0, 4), W - tw - 4); by0 = min(max(by0, 4), H - th - 4)
        cx = min(max(x, bx0), bx0 + tw); cy = min(max(y, by0), by0 + th)
        dr.line([(x, y), (cx, cy)], fill="#1f3b57", width=3)
        dr.ellipse([x - 6, y - 6, x + 6, y + 6], fill="#d4202a", outline="white", width=2)
        dr.rounded_rectangle([bx0, by0, bx0 + tw, by0 + th], radius=7, fill="#fffbe6", outline="#1f3b57", width=3)
        for i, l in enumerate(lines):
            dr.text((bx0 + 8, by0 + 5 + 31 * i), l, fill="#1f3b57", font=FONT_S)
    # recorte
    bg = Image.new("RGB", im.size, (255, 255, 255))
    bb = ImageChops.difference(im, bg).point(lambda v: 255 if v > 10 else 0).getbbox()
    if bb:
        pd = 15; im = im.crop((max(0, bb[0] - pd), max(0, bb[1] - pd), min(W, bb[2] + pd), min(H, bb[3] + pd)))
    im.save(png)

def render(jobs):
    J = []
    for j in jobs:
        jj = {k: j[k] for k in ("parts", "cam", "tgt") if k in j}
        jj["fov"] = j.get("fov", 30); jj["out"] = f"{OUTD}/{j['name']}.png"
        if "light" in j: jj["light"] = j["light"]
        J.append(jj)
    json.dump(J, open("/home/claude/prensa/manual/jobs_man.json", "w"))
    subprocess.run(["node", "/home/claude/render/shot.js", "/home/claude/prensa/manual/jobs_man.json"], check=True, capture_output=True)
    for j in jobs:
        annotate(f"{OUTD}/{j['name']}.png", j)
