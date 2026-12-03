"""AXIS-60 technical product catalog -> HTML -> PDF (A4, 6 pages)."""
import json, base64, io, math, os
from PIL import Image

D = "/home/claude/catalog"
IMG = f"{D}/img"
P = json.load(open(f"{D}/proj.json"))
NAMES = P["_names"]
PHOTO_BUJE = "/mnt/user-data/attachments/10982969-e64d-5b1e-9234-6ec270975d73/2a57ef59-image.jpg"

ACC = "#ee6a1f"; INK = "#1d2127"; MUTE = "#5d6673"; LINE = "#d9dde2"; PANEL = "#f2f3f5"

def crop_alpha(name, pad=20):
    """crop transparent margins; returns (data_uri, w, h, dx, dy)"""
    im = Image.open(f"{IMG}/{name}.png").convert("RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    x0, y0 = max(0, bb[0] - pad), max(0, bb[1] - pad)
    x1, y1 = min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)
    im = im.crop((x0, y0, x1, y1))
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), im.width, im.height, x0, y0

def photo_uri(path, maxw=1100, crop=None):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    im.thumbnail((maxw, maxw * 2))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=86)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def pts(name):
    return P.get(name, [])

def callout_fig(name, labels, disp_mm=180, pt=7.0, cls="", style=""):
    """labels: list of (point name, text, side 'L'/'R'). Text size fixed in print points for a figure shown disp_mm wide."""
    uri, w, h, dx, dy = crop_alpha(name)
    names = NAMES.get(name, [])
    raw = pts(name)
    nL = any(s == "L" for _, _, s in labels); nR = any(s == "R" for _, _, s in labels)
    mc = {sd: max([max(len(l) for l in t.split("\n")) for _, t, s in labels if s == sd] or [0]) for sd in "LR"}
    pt_mm = pt * 0.3528; fs = 40.0
    for _ in range(40):
        sw = {sd: (0.53 * fs * mc[sd] + 2.2 * fs) for sd in "LR"}
        W = w + (sw["L"] if nL else 0) + (sw["R"] if nR else 0)
        fs = pt_mm * W / disp_mm
    lw = fs * 0.075
    L = sw["L"] if nL else 0
    R = sw["R"] if nR else 0
    W = w + L + R
    items = []
    for key, txt, side in labels:
        i = names.index(key) if isinstance(key, str) else key
        x, y = raw[i][0] - dx + L, raw[i][1] - dy
        items.append([x, y, txt, side])
    svg = []
    lh = fs * 1.18
    for side in ("L", "R"):
        col = sorted([it for it in items if it[3] == side], key=lambda t: t[1])
        # vertical spacing
        ys = []
        for it in col:
            nlines = it[2].count("\n") + 1
            hh = nlines * lh
            y = it[1] - hh / 2
            if ys and y < ys[-1][1] + fs * 0.35: y = ys[-1][1] + fs * 0.35
            ys.append((y, y + hh))
        # push back up if overflowing the bottom
        over = (ys[-1][1] - h) if ys else 0
        if over > 0:
            ys = [(a - over, b - over) for a, b in ys]
            for k in range(len(ys) - 2, -1, -1):
                if ys[k][1] + fs * 0.35 > ys[k + 1][0]:
                    s = ys[k][1] + fs * 0.35 - ys[k + 1][0]; ys[k] = (ys[k][0] - s, ys[k][1] - s)
        for it, (ya, yb) in zip(col, ys):
            x, y, txt, _ = it
            lines = txt.split("\n")
            ty = ya + fs * 0.95
            if side == "L":
                tx, anchor, lx = L - fs * 0.7, "end", L - fs * 0.4
            else:
                tx, anchor, lx = L + w + fs * 0.7, "start", L + w + fs * 0.4
            ly = (ya + yb) / 2
            svg.append(f'<polyline points="{x:.0f},{y:.0f} {lx + (fs*0.3 if side=="L" else -fs*0.3):.0f},{ly:.0f} {lx:.0f},{ly:.0f}" fill="none" stroke="{INK}" stroke-width="{lw}"/>')
            svg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{fs*0.24:.0f}" fill="{ACC}" stroke="#fff" stroke-width="{lw}"/>')
            t = "".join(f'<tspan x="{tx:.0f}" dy="{0 if k == 0 else lh:.0f}" {"font-weight=\"600\"" if k == 0 else "fill=\"" + MUTE + "\""}>{l}</tspan>' for k, l in enumerate(lines))
            svg.append(f'<text x="{tx:.0f}" y="{ty:.0f}" font-size="{fs}" text-anchor="{anchor}" fill="{INK}" font-family="Inter">{t}</text>')
    return (f'<svg class="fig {cls}" style="{style}" viewBox="0 0 {W} {h}" xmlns="http://www.w3.org/2000/svg">'
            f'<image href="{uri}" x="{L}" y="0" width="{w}" height="{h}"/>' + "".join(svg) + "</svg>")

def dim_fig(name, segs, fs=34):
    """segs: list of (i, j, text, offset_px, orient 'h'/'v')"""
    uri, w, h, dx, dy = crop_alpha(name, pad=10)
    raw = [(x - dx, y - dy) for x, y in pts(name)]
    PADL, PADB, PADR, PADT = 120, 120, 120, 40
    W, H = w + PADL + PADR, h + PADB + PADT
    s = [f'<image href="{uri}" x="{PADL}" y="{PADT}" width="{w}" height="{h}"/>']
    for i, j, txt, off, o in segs:
        (x1, y1), (x2, y2) = raw[i], raw[j]
        x1 += PADL; x2 += PADL; y1 += PADT; y2 += PADT
        if o == "h":
            yy = max(y1, y2) + off
            s.append(f'<line x1="{x1:.0f}" y1="{y1+6:.0f}" x2="{x1:.0f}" y2="{yy+10:.0f}" stroke="{MUTE}" stroke-width="2"/>')
            s.append(f'<line x1="{x2:.0f}" y1="{y2+6:.0f}" x2="{x2:.0f}" y2="{yy+10:.0f}" stroke="{MUTE}" stroke-width="2"/>')
            s.append(f'<line x1="{x1:.0f}" y1="{yy:.0f}" x2="{x2:.0f}" y2="{yy:.0f}" stroke="{INK}" stroke-width="3" marker-start="url(#a)" marker-end="url(#a)"/>')
            s.append(f'<rect x="{(x1+x2)/2-110:.0f}" y="{yy-24:.0f}" width="220" height="48" fill="#fff"/>')
            s.append(f'<text x="{(x1+x2)/2:.0f}" y="{yy+12:.0f}" font-size="{fs}" text-anchor="middle" font-family="Inter" font-weight="600" fill="{INK}">{txt}</text>')
        else:
            xx = min(x1, x2) - off
            s.append(f'<line x1="{x1-6:.0f}" y1="{y1:.0f}" x2="{xx-10:.0f}" y2="{y1:.0f}" stroke="{MUTE}" stroke-width="2"/>')
            s.append(f'<line x1="{x2-6:.0f}" y1="{y2:.0f}" x2="{xx-10:.0f}" y2="{y2:.0f}" stroke="{MUTE}" stroke-width="2"/>')
            s.append(f'<line x1="{xx:.0f}" y1="{y1:.0f}" x2="{xx:.0f}" y2="{y2:.0f}" stroke="{INK}" stroke-width="3" marker-start="url(#a)" marker-end="url(#a)"/>')
            cy = (y1 + y2) / 2
            s.append(f'<rect x="{xx-26:.0f}" y="{cy-110:.0f}" width="52" height="220" fill="#fff"/>')
            s.append(f'<text x="{xx+12:.0f}" y="{cy:.0f}" font-size="{fs}" text-anchor="middle" font-family="Inter" font-weight="600" fill="{INK}" transform="rotate(-90 {xx+12:.0f} {cy:.0f})">{txt}</text>')
    defs = (f'<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            f'<path d="M0,1 L9,5 L0,9 z" fill="{INK}"/></marker></defs>')
    return f'<svg class="fig" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{defs}' + "".join(s) + "</svg>"

def img(name, cls="", style=""):
    uri, w, h, *_ = crop_alpha(name)
    return f'<img class="{cls}" style="{style}" src="{uri}" alt="{name}">'

LOGO = f'''<svg class="logo" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
<polygon points="60,6 107,33 107,87 60,114 13,87 13,33" fill="{INK}"/>
<polygon points="60,22 93,41 93,79 60,98 27,79 27,41" fill="none" stroke="{ACC}" stroke-width="5"/>
<text x="60" y="73" font-family="Inter Display" font-weight="800" font-size="40" fill="#fff" text-anchor="middle">E3</text></svg>'''

def tag(kind):
    m = {"MEAS": ("Measured", "#1b7f4c"), "MFR": ("Manufacturer", "#2a5ea8"), "CAD": ("CAD", "#5d6673"),
         "CALC": ("Calculated", "#7a4bb3"), "EST": ("Estimated", "#b35a12"), "TEST": ("Tested", "#1b7f4c")}
    t, c = m[kind]
    return f'<span class="tag" style="--c:{c}">{t}</span>'

# ------------------------------------------------------------------ figures
F_MECH = callout_fig("mech", [
    ("wheel", "Handwheel, R 60 mm\nmounts left or right", "R"),
    ("shaft", "½\" hex shaft\nno keys, no set-screw slip", "R"),
    ("pinion", "Twin pinions m 3, z 18\nphased by the hex (3 teeth / 60°)", "R"),
    ("bearing", "4 flanged hex bearings", "R"),
    ("stop", "Depth stop, 0–48 mm\nT-nut in the column slot", "R"),
    ("column", "2020 aluminium column\nprinted socket", "R"),
    ("rail", "MGN9H recirculating-ball\nlinear guide", "L"),
    ("rack", "Twin racks, 11 teeth\nbolted on heat-set inserts", "L"),
    ("slider", "Slider carries tool,\nracks and rail", "L"),
    ("spring", "Return spring, one per side\nfixed M3 pin + nut trap", "L"),
    ("finger", "Stop finger: top, depth\nand bottom hard stops", "L"),
    ("dremel", "Dremel 8250 (ghosted)\nclamp P16 + threaded bushing P17", "L"),
], disp_mm=188, pt=7.2)

F_WHEEL = callout_fig("wheel_back", [
    ("rib_spoke", "Centre rib 1.8 mm\n60 % of the wall", "R"),
    ("wall", "U-section spoke\nuniform 3 mm walls", "R"),
    ("boss", "Knob boss, wall 2.5\nmoulded-in M5 nut", "R"),
    ("hub_ribs", "Hub: 2 rings\n+ 6 radial ribs", "R"),
    ("gusset", "Gussets at the\nspoke–hub joint", "R"),
    ("fillet", "R 3 at spoke root\nR 1 on hand edges", "R"),
], disp_mm=118, pt=6.8)

F_RACK = callout_fig("rack_back", [
    ("pocket", "3 cored pockets", "L"),
    ("boss", "4 bosses Ø7\nwall 1.5 mm", "L"),
    ("rib", "Cross walls =\n2 mm ribs", "L"),
    ("teeth", "Root fillet\nR 1.1 mm", "R"),
    ("wall", "3 mm under\nthe root", "R"),
], disp_mm=70, pt=6.8)

F_GEAR = callout_fig("gear", [
    ("rim", "Rim 6 mm", "L"),
    ("web", "Web 5 mm", "L"),
    ("rib", "6 ribs, 3 mm\nat the 3 gates", "R"),
    ("hub", "Moulded hex\nno set screw", "R"),
    ("tooth", "Root R 1.1", "R"),
], disp_mm=58, pt=6.6)

F_FRONT = dim_fig("front", [(0, 1, "240 mm", 70, "h"), (0, 2, "354 mm", 60, "v")], fs=40)
F_SIDE = dim_fig("side", [(0, 1, "280 mm", 70, "h")], fs=40)

PH_BUJE = photo_uri(PHOTO_BUJE, 900, crop=(150, 250, 1450, 2016))

BASE_SVG = f'''<svg class="fig" viewBox="-10 0 940 500" xmlns="http://www.w3.org/2000/svg" font-family="Inter">
<defs><pattern id="cem" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="16" height="16" fill="#c9c6bd"/>
<circle cx="4" cy="5" r="1.6" fill="#a29f96"/><circle cx="12" cy="11" r="1.2" fill="#8f8c84"/><circle cx="10" cy="3" r="0.9" fill="#b3afa6"/></pattern>
<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{ACC}"/></marker>
<marker id="ak" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>
<rect x="0" y="0" width="900" height="470" fill="#fff"/>
<!-- column + head (simplified) -->
<rect x="470" y="40" width="26" height="250" fill="#cdd2d7" stroke="{INK}" stroke-width="2"/>
<rect x="380" y="95" width="150" height="110" rx="6" fill="#5b6470" stroke="{INK}" stroke-width="2"/>
<rect x="318" y="70" width="52" height="210" rx="10" fill="#3a4149" stroke="{INK}" stroke-width="2"/>
<rect x="440" y="250" width="86" height="42" fill="#4a525d" stroke="{INK}" stroke-width="2"/>
<!-- base shell + cement -->
<rect x="150" y="292" width="600" height="96" rx="6" fill="#4a525d" stroke="{INK}" stroke-width="2"/>
<rect x="162" y="300" width="576" height="80" rx="3" fill="url(#cem)"/>
<line x1="483" y1="292" x2="483" y2="380" stroke="{INK}" stroke-width="3" stroke-dasharray="6 5"/>
<!-- CG + weight -->
<circle cx="450" cy="318" r="13" fill="#fff" stroke="{INK}" stroke-width="2.5"/>
<path d="M450,305 A13,13 0 0 1 463,318 L450,318 Z M450,331 A13,13 0 0 1 437,318 L450,318 Z" fill="{INK}"/>
<line x1="450" y1="335" x2="450" y2="470" stroke="{INK}" stroke-width="3" marker-end="url(#ak)"/>
<text x="462" y="490" font-size="30" font-weight="600" fill="{INK}">m·g ≈ 70 N</text>
<!-- lateral force + tipping edge -->
<line x1="830" y1="110" x2="536" y2="110" stroke="{ACC}" stroke-width="4" marker-end="url(#ar)"/>
<text x="610" y="96" font-size="30" font-weight="600" fill="{ACC}">F lateral</text>
<circle cx="150" cy="388" r="7" fill="{ACC}"/>
<text x="60" y="425" font-size="26" fill="{MUTE}">tipping edge</text>
<line x1="150" y1="455" x2="450" y2="455" stroke="{MUTE}" stroke-width="2" marker-end="url(#ak)" marker-start="url(#ak)"/>
<text x="300" y="448" font-size="26" text-anchor="middle" fill="{MUTE}">d = 120 mm</text>
<line x1="870" y1="110" x2="870" y2="388" stroke="{MUTE}" stroke-width="2" marker-end="url(#ak)" marker-start="url(#ak)"/>
<text x="858" y="250" font-size="26" text-anchor="middle" fill="{MUTE}" transform="rotate(-90 858 250)">h = 300 mm</text>
<!-- callouts -->
<line x1="230" y1="340" x2="100" y2="255" stroke="{INK}" stroke-width="2"/>
<text x="0" y="215" font-size="30" font-weight="600" fill="{INK}">Cement core</text>
<text x="0" y="245" font-size="25" fill="{MUTE}">≈ 5 kg (est.)</text>
<line x1="700" y1="296" x2="720" y2="230" stroke="{INK}" stroke-width="2"/>
<text x="640" y="190" font-size="30" font-weight="600" fill="{INK}">Printed shell</text>
<text x="640" y="220" font-size="25" fill="{MUTE}">= the mould</text>
<line x1="483" y1="360" x2="600" y2="420" stroke="{INK}" stroke-width="2"/>
<text x="606" y="432" font-size="25" fill="{MUTE}">column anchor</text>
<text x="0" y="30" font-size="24" fill="{MUTE}">Schematic section · not to scale</text>
</svg>'''

# ------------------------------------------------------------------ HTML
CSS = f'''
@page {{ size: A4; margin: 0 }}
* {{ box-sizing: border-box }}
html, body {{ margin: 0; padding: 0 }}
body {{ font-family: Inter, sans-serif; color: {INK}; font-size: 8.6pt; line-height: 1.38; -webkit-print-color-adjust: exact; print-color-adjust: exact }}
.page {{ width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; padding: 13mm 13mm 14mm }}
.page:last-child {{ page-break-after: auto }}
h1, h2, h3 {{ font-family: "Inter Display", Inter, sans-serif; margin: 0; letter-spacing: -0.01em }}
h2 {{ font-size: 19pt; font-weight: 800; line-height: 1.05 }}
h3 {{ font-size: 10.5pt; font-weight: 700; margin-bottom: 1.2mm }}
p {{ margin: 0 0 2mm }}
.eyebrow {{ font-size: 7.2pt; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: {ACC}; margin-bottom: 1.5mm }}
.head {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2.2pt solid {INK}; padding-bottom: 2.5mm; margin-bottom: 5mm }}
.head .num {{ font-family: "Inter Display"; font-weight: 800; font-size: 26pt; color: {ACC}; line-height: .9 }}
.foot {{ position: absolute; left: 13mm; right: 13mm; bottom: 7mm; display: flex; justify-content: space-between; font-size: 6.8pt; color: {MUTE}; border-top: .6pt solid {LINE}; padding-top: 1.6mm }}
.fig {{ display: block; width: 100% }}
img {{ display: block; width: 100%; height: auto }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm }}
.grid3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 4mm }}
.panel {{ background: {PANEL}; border-radius: 2.5mm; padding: 4mm }}
.note {{ font-size: 7pt; color: {MUTE} }}
.tag {{ display: inline-block; font-size: 6.2pt; font-weight: 700; letter-spacing: .03em; color: var(--c); border: .7pt solid var(--c); border-radius: 1.2mm; padding: .15mm 1.2mm; white-space: nowrap }}
table {{ width: 100%; border-collapse: collapse; font-size: 8pt }}
th {{ text-align: left; font-size: 6.8pt; letter-spacing: .08em; text-transform: uppercase; color: {MUTE}; font-weight: 700; border-bottom: 1pt solid {INK}; padding: 1.4mm 1.5mm }}
td {{ border-bottom: .5pt solid {LINE}; padding: 1.35mm 1.5mm; vertical-align: top }}
td.k {{ font-weight: 600; width: 30% }}
td.s {{ width: 17%; text-align: right }}
.num-big {{ font-family: "Inter Display"; font-weight: 800; font-size: 20pt; line-height: 1; color: {INK} }}
.num-big small {{ font-size: 9pt; font-weight: 700; color: {MUTE}; margin-left: .6mm }}
ul {{ margin: 0; padding-left: 4mm }} li {{ margin-bottom: 1mm }}
.adv {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3mm 5mm }}
.adv div {{ border-left: 2.2pt solid {ACC}; padding-left: 2.6mm }}
.adv b {{ display: block; font-size: 9pt; margin-bottom: .4mm }}
.feat {{ border-top: 1.4pt solid {INK}; padding-top: 2mm }}
.feat b {{ color: {ACC} }}
.logo {{ width: 15mm; height: 15mm }}
'''

def page(num, eyebrow, title, body, foot_right=""):
    return f'''<section class="page">
<div class="head"><div><div class="eyebrow">{eyebrow}</div><h2>{title}</h2></div><div class="num">{num:02d}</div></div>
{body}
<div class="foot"><span>AXIS-60 · Precision drill press for rotary tools · Team 3, Machine Design, Universidad Panamericana</span><span>{foot_right}</span></div>
</section>'''

# ---------------- page 1: product presentation (cover)
p1 = f'''<section class="page" style="padding:0">
<div style="position:absolute;inset:0 0 auto 0;height:110mm;background:#e9ecef"></div><div style="position:absolute;left:0;right:0;top:110mm;height:1.6mm;background:{ACC}"></div>
<div style="position:absolute;left:13mm;top:12mm;right:13mm;display:flex;align-items:center;gap:4mm;color:{INK}">
 {LOGO}<div><div style="font-size:7.4pt;letter-spacing:.16em;text-transform:uppercase;color:{MUTE};font-weight:700">Team 3 · Machine Design · Universidad Panamericana</div>
 <div style="font-size:7.4pt;color:{MUTE}">Ian Carlo Olivares Chávez · Carlos Emiliano Escamilla Garibay · Manuel Harari López</div></div></div>
<div style="position:absolute;left:13mm;top:40mm;width:100mm;color:{INK}">
 <div style="font-size:7.6pt;letter-spacing:.18em;text-transform:uppercase;color:{ACC};font-weight:700">Precision drill press for rotary tools</div>
 <h1 style="font-size:52pt;font-weight:900;line-height:.92;margin:2mm 0 3mm">AXIS-60</h1>
 <p style="font-size:10.2pt;color:#3a414b;line-height:1.35">Turns a hand-held Dremel 8250 into a vertical drill press with 60 mm of controlled travel, an adjustable depth stop and a cement-filled base.</p>
</div>
<div style="position:absolute;right:9mm;top:9mm;width:80mm">{img("hero")}</div>
<div style="position:absolute;left:13mm;right:13mm;top:119mm">
 <div class="grid2" style="grid-template-columns:96mm 1fr;gap:7mm">
  <div>
   <div class="eyebrow">The product</div>
   <p style="font-size:9.2pt">AXIS-60 holds the rotary tool on a slider that runs on a recirculating-ball linear guide. A handwheel drives two identical rack-and-pinion pairs, one on each side of the guide, so the feed force is shared and the slider is pushed square instead of being levered from one side. Springs return the tool to the top, and three hard stops make every hole the same depth.</p>
   <p style="font-size:9.2pt">The 17 part designs are 3D-printed in PLA and assembled only with M3–M5 screws of 20 mm or less, heat-set inserts and catalogue components (linear guide, 2020 profile, ½" hex shaft and bearings).</p>
   <div class="eyebrow" style="margin-top:4mm">Applications</div>
   <ul style="font-size:8.6pt">
    <li>Drilling PCBs, acrylic, wood and thin aluminium with bits up to 3.2 mm shank</li>
    <li>Installing heat-set inserts in 3D prints (soldering-iron bushing, page 6)</li>
    <li>Model making, jewellery and small-part prototyping</li>
   </ul>
   <div class="eyebrow" style="margin-top:4mm">Customers</div>
   <p style="font-size:8.6pt">Makers and 3D-printing workshops, electronics and university labs, robotics teams (FIRST/FRC) and schools that already own a Dremel.</p>
  </div>
  <div>
   <div class="eyebrow">Why AXIS-60</div>
   <div class="adv">
    <div><b>Twin rack-and-pinion feed</b>Two pinions on one hex shaft share the load. With 150 N on the knob each tooth stays at 14.4 MPa even if one pinion carries it all.</div>
    <div><b>Ball linear guide</b>HIWIN-type MGN9H guide instead of a printed slot. Our lever prototype (V2) failed at its printed slot; this one has no sliding plastic fit.</div>
    <div><b>Repeatable depth</b>Top stop, adjustable depth stop (0–48 mm) and a hard bottom stop at 60 mm.</div>
    <div><b>Heavy, quiet base</b>A cement core of about 5 kg lowers the centre of gravity and raises the force needed to tip the press about 3.4 times.</div>
    <div><b>Left or right hand</b>The handwheel mounts on either end of the hex shaft without reprinting parts.</div>
    <div><b>One tool, two jobs</b>Swap one bushing and the same press holds a soldering iron to set heat-set inserts.</div>
    <div><b>Open and repairable</b>Standard fasteners, printable spares, parametric CAD, 15 drawings and a 14-step manual.</div>
    <div><b>Path to production</b>Moulding-ready part designs (page 4) and a metal V4 with cast base and cut steel gears.</div>
   </div>
  </div>
 </div>
</div>
<div class="foot"><span>AXIS-60 · Technical product catalog · December 2026</span><span>All product images are CAD renders unless marked as photographs.</span></div>
</section>'''

# ---------------- page 2: technical specifications
SPEC = [
    ("Overall size (W × D × H)", "240 × 280 × 354 mm with Dremel 8250", "CAD"),
    ("Total weight", "≈ 7 kg: base with cement ≈ 5 kg, printed parts ≈ 0.94 kg, tool 0.59 kg, hardware ≈ 0.6 kg", "EST"),
    ("Moving mass (slider + tool)", "≈ 0.97 kg", "CAD"),
    ("Rotary tool", "Dremel 8250, 12 V brushless", "MFR"),
    ("Spindle speed", "5,000–30,000 rpm, variable (power not published)", "MFR"),
    ("Bit holder capacity", "Up to 3.2 mm (⅛\") shank", "MFR"),
    ("Spindle travel", "60 mm", "CAD"),
    ("Depth stop", "Adjustable 0–48 mm, plus top and bottom hard stops", "CAD"),
    ("Throat (spindle axis to column)", "105 mm", "CAD"),
    ("Nose-to-base clearance (top)", "62 mm", "CAD"),
    ("Transmission", "Twin rack & pinion, m 3, z 18, Ø 54 mm pitch; 169.6 mm per handwheel turn", "CALC"),
    ("Handwheel", "3 spokes, R 60 mm; full stroke in 127° of rotation; mechanical advantage 2.22", "CALC"),
    ("Max. feed force", "333 N at the bit with 150 N on the knob", "CALC"),
    ("Guide", "MGN9H carriage on a 200 mm MGN9 rail", "MFR"),
    ("Return", "2 extension springs, target ≥ 12 N at the top (moving weight + friction ≈ 10.5 N)", "CALC"),
    ("Materials", "PLA (printed parts), Al 6063-T5 column, steel guide, ½\" hex shaft (Al 6061-T6 design case), cement-mortar base core", "CAD"),
    ("Manufacturing", "FDM printing (17 parts, ≈ 38 h), heat-set M3 inserts at ≈ 190 °C, shaft cut to 185 mm, cement cast into the base", "EST"),
    ("Fasteners", "63 screws M3–M5 ≤ 20 mm, 20 nuts, 30 M3 inserts, 9 M5 T-nuts", "CAD"),
]
rows = "".join(f'<tr><td class="k">{a}</td><td>{b}</td><td class="s">{tag(c)}</td></tr>' for a, b, c in SPEC)
p2 = page(2, "Technical specifications", "Specifications and dimensions", f'''
<div class="grid2" style="grid-template-columns:1fr 62mm;gap:6mm">
 <div><table><tr><th>Characteristic</th><th>Value</th><th style="text-align:right">Source</th></tr>{rows}</table>
  <p class="note" style="margin-top:2.5mm">{tag("MEAS")} measured on the prototype · {tag("TEST")} checked on a printed part · {tag("MFR")} manufacturer data sheet · {tag("CAD")} read from the CAD model · {tag("CALC")} calculated (calculation report) · {tag("EST")} estimate. No value on this page has been measured on the assembled prototype yet; the bench test plan (stroke, backlash, spring force, squareness) is listed on page 6.</p>
 </div>
 <div style="display:flex;flex-direction:column;gap:4mm">
  <div><div class="eyebrow">Front view</div>{F_FRONT}</div>
  <div><div class="eyebrow">Side view</div>{F_SIDE}</div>
  <p class="note">Orthographic CAD views, home position. Base footprint from the reference base model.</p>
 </div>
</div>''', "Page 2 of 6")

# ---------------- page 3: mechanism, feed & return, standard parts
p3 = page(3, "Engineering design features · mechanism", "Feed, return and transmission", f'''
<div style="margin:-1mm -4mm 2mm">{F_MECH}</div>
<p class="note" style="text-align:center;margin-top:-1mm">Cut-away render: right half of the head, right side cover and collar removed; handwheel and tool shown transparent.</p>
<div class="grid3" style="margin-top:3mm">
 <div class="feat"><h3>Mechanical transmission</h3>The handwheel turns a ½" hex shaft carried by four flanged hex bearings. Two identical pinions (m 3, z 18) sit on the shaft; 60° of hex equals exactly 3 teeth, so both pinions are phased automatically. Centre distance is opened by 0.34 mm to give 0.25 mm of backlash; the CAD shows 0.118 mm of clearance per flank over the whole stroke.</div>
 <div class="feat"><h3>Feed and return</h3>One turn of the handwheel moves the slider 169.6 mm, so the 60 mm stroke takes 127°. A finger on the slider meets three hard stops: the head (top), the adjustable block on the column (depth, 0–48 mm) and the socket (bottom, 60 mm). One extension spring per side hangs from a fixed M3 pin in the side cover and lifts the slider back when the handwheel is released.</div>
 <div class="feat"><h3>Standard commercial components</h3>MGN9H linear guide, 2020 aluminium profile, ½" FRC hex shaft and REV-type flanged hex bearings, M3–M5 screws (≤ 20 mm), M3 heat-set inserts, M5 T-nuts and kit extension springs. The tool itself is an unmodified Dremel 8250 held by its 3/4"-12 nose thread.</div>
</div>
<div class="panel" style="margin-top:4mm;display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;text-align:left">
 <div><div class="num-big">2.22<small>×</small></div><div class="note">mechanical advantage (R 60 / r 27)</div></div>
 <div><div class="num-big">14.4<small>MPa</small></div><div class="note">tooth bending stress, Lewis, 150 N on knob, one pinion (PLA limit 15 MPa)</div></div>
 <div><div class="num-big">≈ 7<small>n</small></div><div class="note">safety factor of the hex shaft, Von Mises, Al 6061-T6 case</div></div>
 <div><div class="num-big">0<small>clashes</small></div><div class="note">solid-solid interference check at 7 positions, 0–60 mm</div></div>
</div>''', "Page 3 of 6")

# ---------------- page 4: injection-moulding features
p4 = page(4, "Engineering design features · plastic part design", "Designed for injection moulding", f'''
<p style="font-size:8.8pt">The prototype is printed, so its parts are solid. The parts that would be moulded first in production already have their moulded geometry defined. The renders show those production-intent versions: pinion and rack in POM, handwheel in PA6-GF30.</p>
<div class="grid2" style="grid-template-columns:118mm 1fr;gap:6mm;margin-top:2mm;align-items:center">
 <div><div class="eyebrow">P13 handwheel · rear view</div>{F_WHEEL}</div>
 <div><div class="eyebrow">P06 pinion</div>{F_GEAR}</div>
</div>
<div class="grid2" style="grid-template-columns:70mm 1fr;gap:8mm;margin-top:4mm;align-items:start">
 <div><div class="eyebrow">P07 rack · rear view</div>{F_RACK}</div>
 <div>
  <table>
   <tr><th>Guideline</th><th>How it is applied</th></tr>
   <tr><td class="k">Uniform wall</td><td>3 mm spoke walls, 6 mm gear rim, 5 mm web; no section above 1.5× nominal, so no sink marks.</td></tr>
   <tr><td class="k">Ribs</td><td>50–60 % of the wall they stiffen, height ≤ 3× thickness (spoke, hub, gear web, rack walls).</td></tr>
   <tr><td class="k">Bosses</td><td>Wall 1.5–2.5 mm, tied to walls with ribs; moulded-in M5 nuts and M3 inserts.</td></tr>
   <tr><td class="k">Gussets</td><td>Triangular gussets where each spoke meets the hub ring.</td></tr>
   <tr><td class="k">Fillets</td><td>R 0.38·m at tooth roots, R 3 at the spoke root, R 1 on edges the hand touches.</td></tr>
   <tr><td class="k">Draft</td><td>1–1.5° on webs, hubs and pockets; gear teeth at 0° in a polished cavity.</td></tr>
   <tr><td class="k">Gates and vents</td><td>3 pin gates at 120° on the gear web; vents of 0.015–0.02 mm at the tooth tips.</td></tr>
   <tr><td class="k">Fit</td><td>Same tooth profile and interfaces as the printed part, so moulded parts drop into the assembly.</td></tr>
  </table>
 </div>
</div>''', "Page 4 of 6")

# ---------------- page 5: stability + DFM/DFA
STAB = [
    ("Mass", "Raises total mass from ≈ 2 kg to ≈ 7 kg (est.)", "Higher inertia: the base moves less under the same cutting force."),
    ("Stability", "Lateral force to tip the press at 300 mm: ≈ 8 N without cement → ≈ 28 N with cement (calc., est. masses)", "The press stays planted when the handwheel is pulled sideways."),
    ("Stiffness", "Cement makes the base a thick, solid slab instead of a printed shell", "The base does not flex; column stiffness is set by the 2020 profile (0.12° under 50 N, calc.)."),
    ("Damping", "Cement and its interface with the shell dissipate vibration energy", "Expected to quiet the tool at high rpm; not measured yet."),
]
srows = "".join(f'<tr><td class="k">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in STAB)
p5 = page(5, "Structural stability · DFM / DFA", "Stable base, simple build", f'''
<div class="grid2" style="grid-template-columns:1fr 1fr;gap:6mm">
 <div>
  <h3>Cement-filled base</h3>
  <p>The base is a printed shell used as a mould and filled with cement mortar. It adds about 5 kg (team estimate) right under the work, which lowers the centre of gravity. In use the base is also held to the bench with two C-clamps.</p>
  {BASE_SVG}
  <p class="note">Tipping force F = m·g·d / h, with the centre of gravity assumed on the base centre line. 2.1 kg without cement, 7.1 kg with it (estimated masses).</p>
 </div>
 <div>
  <h3>Four separate benefits</h3>
  <table><tr><th>Effect</th><th>What the cement does</th><th>Benefit in drilling</th></tr>{srows}</table>
  <p class="note" style="margin-top:2mm">Mass, stability, stiffness and damping are different properties. Only mass and tipping force are quantified here; damping will be checked with a tap test once the base has cured.</p>
 </div>
</div>
<div class="grid2" style="grid-template-columns:1.05fr 1fr;gap:6mm;margin-top:4mm;align-items:start">
 <div><div class="eyebrow">Exploded view</div>{img("exploded")}</div>
 <div>
  <h3>Design for manufacturing and assembly</h3>
  <ul>
   <li><b>Additive manufacturing:</b> 17 part designs, each with a set print orientation chosen to avoid supports; the head is split in two halves for that reason. Total ≈ 0.94 kg of PLA and ≈ 38 h of printing.</li>
   <li><b>Fewer parts:</b> one hex shaft drives both pinions and the handwheel; the slider carries rail, racks, tool clamp and spring pins in one part.</li>
   <li><b>Standard hardware:</b> only M3, M4 and M5 screws up to 20 mm, so one small kit builds the press.</li>
   <li><b>Assembly:</b> heat-set inserts instead of tapped plastic, nut traps printed in, a 14-step manual with checklists. Every joint was checked for screw length and clashes in CAD.</li>
   <li><b>Maintenance:</b> any printed part can be reprinted from the STL set; gears and racks unbolt without touching the guide.</li>
   <li><b>Materials:</b> PLA for the prototype; POM for gears and racks and PA6-GF30 for the handwheel in moulded production.</li>
   <li><b>Industrial scale:</b> the V4 design moves to a cast-iron base, cast aluminium head and cut 1045 steel gears (tooth n ≈ 3.9, contact n ≈ 2.5).</li>
  </ul>
 </div>
</div>''', "Page 5 of 6")

# ---------------- page 6: functional performance + accessory
PERF = [
    ("Full stroke", "60 mm in 127° of handwheel rotation", "CALC"),
    ("Clash-free motion", "No interference at 0, 10 … 60 mm; only the stop finger touches its stop", "CAD"),
    ("Backlash", "0.25 mm designed; 0.118 mm per flank in CAD", "CAD"),
    ("Gear strength", "14.4 MPa per tooth at 150 N on the knob, one pinion loaded (≤ 15 MPa)", "CALC"),
    ("Shaft", "Safety factor ≈ 7 (Von Mises, Al 6061-T6)", "CALC"),
    ("Guide load", "MGN9H moment in normal use 2–3 N·m; static factor 6–9", "CALC"),
    ("Tipping resistance", "≈ 28 N at 300 mm with the cement base", "CALC"),
    ("Soldering-iron bushing", "Fits the P16 clamp from below; holds a 908S iron (Ø21 handle) with three M5 set screws", "TEST"),
]
prow = "".join(f'<tr><td class="k">{a}</td><td>{b}</td><td class="s">{tag(c)}</td></tr>' for a, b, c in PERF)
p6 = page(6, "Functional performance", "What it does, and how we know", f'''
<div class="grid2" style="grid-template-columns:1.12fr 1fr;gap:6mm">
 <div>
  <table><tr><th>Capability</th><th>Result</th><th style="text-align:right">Evidence</th></tr>{prow}</table>
  <h3 style="margin-top:4mm">Bench tests on the assembled prototype</h3>
  <p>Before any of the calculated values are quoted as measured, the team runs: full stroke without springs (no hard spots), backlash with feeler gauges (target 0.2–0.3 mm), spring constant k with known water masses, spring return force at the top (≥ 12 N), squareness of the spindle to the base with a combination square and dial indicator, and a 20-cycle run.</p>
  <h3 style="margin-top:3mm">Practical advantages</h3>
  <ul>
   <li>The linear guide and the three hard stops are designed to give square holes at a repeatable depth.</li>
   <li>Both hands stay off the tool; the handwheel gives 2.2× the force of a direct push.</li>
   <li>The tool lifts itself out of the hole when the handwheel is released.</li>
  </ul>
 </div>
 <div>
  <div class="eyebrow">Accessory · soldering-iron bushing</div>
  <div class="grid2" style="gap:3mm;align-items:end">
   <figure style="margin:0"><img src="{PH_BUJE}" style="width:100%;border-radius:2mm;display:block"><figcaption class="note" style="margin-top:1mm">Photograph: printed bushing on a 908S 80 W iron.</figcaption></figure>
   <figure style="margin:0">{img("iron")}<figcaption class="note" style="margin-top:1mm">CAD: iron mounted in the press.</figcaption></figure>
  </div>
  <p style="margin-top:3mm">The Dremel bushing (P17) is replaced by a one-piece bushing that slides into the same clamp from below. Three M5 set screws at 120° centre and lock the iron handle. The press then lowers the iron straight and stops it at the set depth, so heat-set inserts go in square and flush.</p>
  <div class="panel" style="margin-top:3mm">
   <h3>Roadmap</h3>
   <p style="margin:0">V1 concept → V2 lever with slot (slot failed) → <b>V3 AXIS-60, printed</b> → V4 industrial: cast-iron base, cast aluminium head, cut steel gears, MGN12H guide.</p>
  </div>
 </div>
</div>''', "Page 6 of 6")

html = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>AXIS-60 Catalog</title><style>{CSS}</style></head><body>{p1}{p2}{p3}{p4}{p5}{p6}</body></html>'
open(f"{D}/catalog.html", "w").write(html)

from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page()
    pg.goto(f"file://{D}/catalog.html"); pg.wait_for_timeout(600)
    pg.pdf(path=f"{D}/AXIS-60_Technical_Catalog_Team3.pdf", format="A4", print_background=True, prefer_css_page_size=True)
    b.close()
print("ok")
