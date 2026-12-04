"""AXIS-60 technical product catalog (v2) -> catalog.html -> PDF via headless Chrome/Edge.

Usage:  python catalog/build_catalog.py
Edit MEASURED below as bench results come in: any value set there switches the matching
spec to a green "Measured" badge automatically. Drop real photographs in catalog/photos/
(see PHOTO_SLOTS) and they replace the CAD renders in those slots.
"""
import os, subprocess, shutil, html
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "img"
PHOTOS = ROOT / "photos"
OUT_HTML = ROOT / "catalog.html"
OUT_PDF = ROOT.parent / "entregables" / "07_Catalogo" / "AXIS-60_Technical_Catalog_Team3.pdf"

# ---------------------------------------------------------------- bench measurements
# Fill these in (as strings, with units) when measured on the assembled prototype.
MEASURED = {
    "total_mass": "5.0 kg complete, with the Dremel (base with mortar 3.5 kg)",
    "base_mass": "3.5 kg, printed shell + mortar",
    "stroke": None,          # e.g. "60.0 mm"
    "backlash": "No play in the guide; ≤ 2 mm at the tool, from gear backlash only",
    "return_force": None,    # e.g. "13 N"
    "squareness": None,      # e.g. "0.3 mm over 50 mm"
    "cycles": None,          # e.g. "20 / 20 cycles, no binding"
}

# Optional photographs. File name in catalog/photos/ -> slot. Missing ones fall back to CAD.
PHOTO_SLOTS = {
    "hero": "hero.jpg",            # complete press, cover
    "operation": "operation.jpg",  # drilling, page 6
    "base": "base.jpg",            # cement-filled base, page 5
    "insert": "insert.jpg",        # soldering iron setting a brass insert, cover + page 6
    "iron": "iron.jpg",            # press with the soldering iron mounted, page 6
    "strip_lower": "strip_lower.jpg",  # iron lowering an insert, page 6 strip
    "strip_done": "strip_done.jpg",    # part with inserts set, page 6 strip
    "strip_drill": "strip_drill.jpg",  # drilling with chips on the base, page 6 strip
}

ACC = "#ee6a1f"; INK = "#16191d"; MUTE = "#5d6673"


def photo(slot):
    p = PHOTOS / PHOTO_SLOTS[slot]
    return f"photos/{PHOTO_SLOTS[slot]}" if p.exists() else None


def img_size(name):
    with Image.open(IMG / name) as im:
        return im.size


def badge(kind):
    lab = {"meas": "Measured", "test": "Tested", "mfr": "Manufacturer", "cad": "CAD",
           "calc": "Calculated", "est": "Estimated"}[kind]
    return f'<span class="b b-{kind}">{lab}</span>'


def m(key, fallback, kind):
    """measured value if available, else fallback with its badge"""
    if MEASURED.get(key):
        return MEASURED[key], "meas"
    return fallback, kind


# ---------------------------------------------------------------- annotated figure
def callouts(name, width_mm, labels, pt=7.0, tag="CAD render", cls="", inset=0.0):
    """labels: (x, y, side 'L'|'R', label_y, title, sub). Coordinates in image pixels; sub may hold '\\n'.
    Text columns (gutters) are sized automatically so `pt` prints at the given figure width.
    inset: fraction of the gutter that may overlap empty image margin (0..0.9)."""
    w, h = img_size(name)
    chars = {sd: max([max(len(t), *(len(l) for l in (s or "").split("\n"))) for _, _, side, _, t, s in labels if side == sd] or [0]) for sd in "LR"}
    g = {"L": 0.0, "R": 0.0}
    for _ in range(60):
        W = w + g["L"] + g["R"]
        fs = pt / (width_mm / 25.4 * 72) * W
        g = {sd: (chars[sd] * 0.56 * fs + fs * 1.6) * (1 - inset) if chars[sd] else 0 for sd in "LR"}
    gl, gr = g["L"], g["R"]
    W = w + gl + gr
    fs = pt / (width_mm / 25.4 * 72) * W
    lw = fs * 0.08
    s = [f'<image href="img/{name}" x="{gl:.0f}" y="0" width="{w}" height="{h}"/>']
    for x, y, side, ly, title, sub in labels:
        x += gl
        if side == "L":
            tx, anchor = fs * 0.2, "start"
            ex = tx + max(len(title) * 0.6, *(len(l) * 0.52 for l in (sub or "").split("\n"))) * fs + fs * 0.3
            ex = max(ex, gl * 0.6)
            knee = ex + fs * 0.9
        else:
            tx, anchor = W - fs * 0.2, "end"
            ex = tx - max(len(title) * 0.6, *(len(l) * 0.52 for l in (sub or "").split("\n"))) * fs - fs * 0.3
            ex = min(ex, W - gr * 0.6)
            knee = ex - fs * 0.9
        s.append(f'<polyline points="{x:.0f},{y:.0f} {knee:.0f},{ly:.0f} {ex:.0f},{ly:.0f}" '
                 f'fill="none" stroke="{INK}" stroke-width="{lw:.1f}"/>')
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{fs*0.3:.0f}" fill="{ACC}" stroke="#fff" stroke-width="{lw*1.5:.1f}"/>')
        t = f'<tspan x="{tx:.0f}" dy="0" font-weight="700">{html.escape(title)}</tspan>'
        for line in (sub or "").split("\n"):
            if line:
                t += f'<tspan x="{tx:.0f}" dy="{fs*1.13:.0f}" fill="{MUTE}">{html.escape(line)}</tspan>'
        s.append(f'<text x="{tx:.0f}" y="{ly + fs*0.35:.0f}" font-size="{fs:.0f}" text-anchor="{anchor}" '
                 f'fill="{INK}" font-family="Segoe UI">{t}</text>')
    chip = f'<span class="chip">{tag}</span>' if tag else ""
    return (f'<div class="fig {cls}" style="width:{width_mm}mm">{chip}'
            f'<svg viewBox="0 0 {W} {h}" xmlns="http://www.w3.org/2000/svg">{"".join(s)}</svg></div>')


def dims(name, width_mm, segs, pad=(70, 30, 30, 70)):
    """segs: (x1, y1, x2, y2, text, 'h'|'v', offset). Dimension lines in image pixels."""
    w, h = img_size(name)
    L, T, R, B = pad
    W, H = w + L + R, h + T + B
    fs = 7 / (width_mm / 25.4 * 72) * W
    s = [f'<defs><marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
         f'<path d="M0,1 L10,5 L0,9 z" fill="{INK}"/></marker></defs>',
         f'<image href="img/{name}" x="{L}" y="{T}" width="{w}" height="{h}"/>']
    for x1, y1, x2, y2, txt, o, off in segs:
        x1 += L; x2 += L; y1 += T; y2 += T
        if o == "h":
            yy = max(y1, y2) + off
            for xx, y0 in ((x1, y1), (x2, y2)):
                s.append(f'<line x1="{xx}" y1="{y0+6}" x2="{xx}" y2="{yy+8}" stroke="#9aa1aa" stroke-width="2"/>')
            s.append(f'<line x1="{x1}" y1="{yy}" x2="{x2}" y2="{yy}" stroke="{INK}" stroke-width="2.5" marker-start="url(#ar)" marker-end="url(#ar)"/>')
            s.append(f'<rect x="{(x1+x2)/2 - fs*2.2:.0f}" y="{yy - fs*0.75:.0f}" width="{fs*4.4:.0f}" height="{fs*1.5:.0f}" fill="#fff"/>')
            s.append(f'<text x="{(x1+x2)/2:.0f}" y="{yy + fs*0.35:.0f}" font-size="{fs:.0f}" text-anchor="middle" font-weight="700" font-family="Segoe UI" fill="{INK}">{txt}</text>')
        else:
            xx = min(x1, x2) - off
            for yv, x0 in ((y1, x1), (y2, x2)):
                s.append(f'<line x1="{x0-6}" y1="{yv}" x2="{xx-8}" y2="{yv}" stroke="#9aa1aa" stroke-width="2"/>')
            s.append(f'<line x1="{xx}" y1="{y1}" x2="{xx}" y2="{y2}" stroke="{INK}" stroke-width="2.5" marker-start="url(#ar)" marker-end="url(#ar)"/>')
            cy = (y1 + y2) / 2
            s.append(f'<rect x="{xx - fs*0.75:.0f}" y="{cy - fs*2.2:.0f}" width="{fs*1.5:.0f}" height="{fs*4.4:.0f}" fill="#fff"/>')
            s.append(f'<text x="{xx + fs*0.35:.0f}" y="{cy:.0f}" font-size="{fs:.0f}" text-anchor="middle" font-weight="700" font-family="Segoe UI" fill="{INK}" transform="rotate(-90 {xx + fs*0.35:.0f} {cy:.0f})">{txt}</text>')
    return f'<svg style="width:{width_mm}mm;display:block" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{"".join(s)}</svg>'


LOGO = f'''<svg class="logo" viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
<polygon points="50,3 91,26.5 91,73.5 50,97 9,73.5 9,26.5" fill="{INK}" stroke="{ACC}" stroke-width="5"/>
<polygon points="50,17 79,33.5 79,66.5 50,83 21,66.5 21,33.5" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="2"/>
<text x="50" y="62" text-anchor="middle" font-family="Bahnschrift" font-weight="700" font-size="34" fill="#fff">E<tspan fill="{ACC}">3</tspan></text></svg>'''


def header(kicker, title, num):
    return (f'<div class="ph"><div><div class="kick">{kicker}</div><h2>{title}</h2></div>'
            f'<div class="pnum">{num:02d}</div></div>')


REPO = "https://github.com/Happenedspice17/diseno-de-maquinas"
REPO_SHORT = "github.com/Happenedspice17/diseno-de-maquinas"


def footer(num):
    return (f'<div class="pf"><span><b>AXIS-60</b> &nbsp;Precision drill press for rotary tools · Team 3 · Machine Design · Universidad Panamericana</span>'
            f'<span><a class="gh" href="{REPO}">{REPO_SHORT}</a> &nbsp;·&nbsp; {num} / 6</span></div>')


# ================================================================== PAGE 1 — cover
def page1():
    hero = photo("hero")
    if hero:
        ins = photo("insert")
        inset = (f'<div class="hero-inset"><img src="{ins}"><div><b>Swap to a soldering iron</b>'
                 f'<span>set brass heat-set inserts square &amp; flush</span></div></div>') if ins else ""
        hero_html = (f'<div class="hero-photo"><img src="{hero}"><span class="chip dark">Photograph · prototype drilling with a Dremel 8250</span></div>'
                     f'<div class="hero-tag"><b>2 tools</b><span>1 press</span></div>{inset}')
    else:
        hero_html = '<img class="hero-img" src="img/hero.png"><span class="chip dark hero-chip">CAD render · V3 prototype geometry</span>'
    hot = [  # hotspots on the hero render (percent of the hero box)
        (52, 27, "MGN9H ball linear guide"),
        (79, 39, "Twin rack &amp; pinion, handwheel R60"),
        (61, 64, "Depth stop 0–48 mm"),
        (24, 86, "Cement-core base"),
    ] if not hero else []
    hots = "".join(f'<div class="hot{" flip" if x > 60 else ""}" style="left:{x}%;top:{y}%"><i></i><span>{t}</span></div>' for x, y, t in hot)
    stats = [("60", "mm", "guided spindle travel", "CAD"), ("333", "N", "max. force at the bit", "Calc."),
             ("2.22", "×", "handwheel mechanical advantage", "Calc."), ("2", "tools", "Dremel drilling + brass-insert iron", "Tested"),
             ("30k", "rpm", "max. speed, Dremel 8250", "Mfr.")]
    st = "".join(f'<div class="st"><div class="sv">{v}<small>{u}</small></div><div class="sl">{l}</div><div class="ss">{src}</div></div>' for v, u, l, src in stats)
    adv = [
        ("Drill and insert, one press", "Drill with the Dremel 8250, then swap in the soldering-iron bushing and set brass heat-set inserts in 3D prints — straight, flush, at a fixed depth."),
        ("Square, guided feed", "The tool rides a recirculating-ball MGN9H carriage, not a plastic slot or a single pivot."),
        ("Load shared by two gears", "Two identical pinions on one ½\" hex shaft push both sides of the slider: 14.4 MPa per tooth even if one pinion carries all the load."),
        ("Repeatable depth", "Top stop, adjustable depth block (0–48 mm) and a hard bottom stop at 60 mm."),
        ("Heavy, planted base", "A cement core raises the force needed to tip the press about 2.6× (5.0 kg measured)."),
        ("Self-return", "Two extension springs lift the 0.97 kg moving assembly back to the top."),
    ]
    advh = "".join(f'<div class="adv"><div class="an">{i+1:02d}</div><div><b>{t}</b><p>{d}</p></div></div>' for i, (t, d) in enumerate(adv))
    return f'''
<section class="page cover">
  <div class="cv-top">
    <div class="cv-brand">{LOGO}<div><b>TEAM 3</b><br>Machine Design · Universidad Panamericana · Fall 2026</div></div>
    <div class="cv-left">
      <div class="kick">Precision bench press · drilling &amp; brass heat-set inserts</div>
      <h1>AXIS<span>-</span>60</h1>
      <p class="lead">Turns a hand-held Dremel&nbsp;8250 into a true vertical drill press: 60&nbsp;mm of ball-guided travel, twin rack-and-pinion feed and a depth you can repeat hole after hole. Swap the Dremel for a soldering iron and the same press sets <b>brass heat-set inserts</b>.</p>
      <div class="team">Ian Carlo Olivares Chávez<br>Carlos Emiliano Escamilla Garibay<br>Manuel Harari López</div>
      <a class="cv-gh" href="{REPO}"><b>CAD, drawings, video &amp; source files</b>{REPO_SHORT}</a>
    </div>
    <div class="cv-hero">{hero_html}{hots}</div>
  </div>
  <div class="stats">{st}</div>
  <div class="cv-body">
    <div class="col">
      <h3>The product</h3>
      <p>AXIS-60 clamps a Dremel 8250 by its 3/4"-12 nose thread to a slider that runs on a linear ball guide. A three-spoke handwheel turns a ½" hex shaft carrying two pinions, one on each side of the guide, so the slider is pushed square instead of levered from one side. Springs return the tool; three hard stops set every hole to the same depth.</p>
      <h3>Applications</h3>
      <ul><li>Drilling PCBs, acrylic, wood and thin aluminium (bits up to 3.2 mm shank)</li>
      <li><b>Setting brass heat-set inserts</b> in 3D prints with the soldering-iron bushing</li>
      <li>Model making, jewellery and small-part prototyping</li></ul>
      <h3>Who it is for</h3>
      <p>Maker spaces and 3D-printing shops, electronics and university labs, robotics teams and schools that already own a Dremel.</p>
    </div>
    <div class="col wide"><h3>Why choose AXIS-60</h3><div class="advs">{advh}</div></div>
  </div>
</section>'''


# ================================================================== PAGE 2 — specifications
def page2():
    tm, tmk = m("total_mass", "≈ 7 kg (base with cement ≈ 5 kg, printed parts 0.94 kg, tool 0.59 kg, hardware ≈ 0.6 kg)", "est")
    st, stk = m("stroke", "60 mm", "cad")
    rows = [
        ("Overall size (W × D × H)", "240 × 280 × 354 mm with the Dremel 8250", "cad"),
        ("Total weight", tm, tmk),
        ("Moving mass (slider + tool)", "0.97 kg (9.5 N)", "cad"),
        ("Rotary tool", "Dremel 8250, 12 V brushless motor (power in W not published)", "mfr"),
        ("Second tool", "Soldering iron (908S, Ø 21 mm handle) in bushing P17-C: sets brass heat-set inserts", "test"),
        ("Spindle speed", "5,000 – 30,000 rpm, variable", "mfr"),
        ("Bit holding capacity", "Collet, shanks up to 3.2 mm (⅛\")", "mfr"),
        ("Spindle travel", st, stk),
        ("Depth control", "Adjustable stop 0 – 48 mm + top and bottom hard stops", "cad"),
        ("Throat (spindle axis → column)", "105 mm", "cad"),
        ("Nose-to-table clearance (top)", "62 mm", "cad"),
        ("Transmission", "Twin rack &amp; pinion, m 3, z 18, Ø 54 mm pitch; 169.6 mm of travel per handwheel turn", "calc"),
        ("Handwheel", "3 spokes, R 60 mm; mechanical advantage 2.22", "calc"),
        ("Max. feed force", "333 N at the bit with 150 N on a knob", "calc"),
        ("Linear guide", "MGN9H carriage on a 200 mm MGN9 rail", "mfr"),
        ("Return", "2 extension springs; target ≥ 12 N at the top vs 10.5 N weight + friction", "calc"),
        ("Materials", "PLA (17 printed designs), 2020 Al-6063 column, steel rail, ½\" hex shaft, cement-mortar base core", "cad"),
        ("Manufacturing", "FDM printing ≈ 38 h, M3 heat-set inserts at ≈ 190 °C, cement cast in the base", "est"),
        ("Fasteners", "63 screws M3 / M4 / M5, all ≤ 20 mm; 20 nuts; 30 inserts; 9 T-nuts", "cad"),
    ]
    tr = "".join(f'<tr><td>{a}</td><td>{b}</td><td>{badge(k)}</td></tr>' for a, b, k in rows)
    front = dims("front.png", 46, [(0, 1150, 782, 1150, "240 mm", "h", 40), (0, 0, 0, 1150, "354 mm", "v", 30)], pad=(80, 10, 10, 80))
    side = dims("side.png", 56, [(0, 1150, 911, 1150, "280 mm", "h", 40), (461, 895, 797, 895, "105 throat", "h", 20)], pad=(20, 10, 10, 80))
    cmp_rows = [
        ("Guidance", "Ball carriage on a steel rail", "Plastic slide or single pivot"),
        ("Feed", "Handwheel, twin rack &amp; pinion, 2.22×", "Lever arm on one side"),
        ("Depth", "3 hard stops, 0–48 mm adjustable", "Often none or friction collar"),
        ("Return", "Two springs, both sides", "One spring or gravity"),
        ("Base", "Cement core, 240 × 280 mm", "Thin plate or plastic foot"),
        ("Service", "Standard screws, printable spares", "Proprietary parts"),
        ("Tools", "Dremel + soldering iron for brass inserts", "Rotary tool only"),
    ]
    ct = "".join(f'<tr><td>{a}</td><td class="us">{b}</td><td>{c}</td></tr>' for a, b, c in cmp_rows)
    return f'''
<section class="page">
  {header("Technical specifications", "Specifications &amp; dimensions", 2)}
  <div class="g2" style="grid-template-columns: 1fr 58mm; gap:5mm">
    <div>
      <table class="spec"><thead><tr><th>Characteristic</th><th>Value</th><th>Source</th></tr></thead><tbody>{tr}</tbody></table>
      <div class="legend">{badge("meas")} measured on the assembled prototype {badge("test")} checked on a printed part {badge("mfr")} manufacturer data {badge("cad")} read from the CAD model {badge("calc")} calculated (design report) {badge("est")} team estimate</div>
    </div>
    <div class="dimcol">
      <div class="cap-t">Front view</div>{front}
      <div class="cap-t" style="margin-top:3mm">Side view</div>{side}
      <div class="cap">Orthographic CAD views, slider at home position. Base footprint from the reference base model.</div>
    </div>
  </div>
  <div class="cmp">
    <div class="cmp-h"><h3>AXIS-60 vs. a conventional lever-type rotary-tool stand</h3><p>Design-level comparison: what each architecture uses, not a measured benchmark.</p></div>
    <table><thead><tr><th></th><th class="us">AXIS-60</th><th>Typical lever stand (incl. our own V2)</th></tr></thead><tbody>{ct}</tbody></table>
  </div>
  {footer(2)}
</section>'''


# ================================================================== PAGE 3 — mechanism
def page3():
    fig = callouts("mech.png", 182, [
        (560, 205, "L", 150, "Slider on MGN9H guide", "carries tool, racks, rail"),
        (815, 300, "L", 290, "Twin racks, m 3, 11 teeth", "on M3 heat-set inserts"),
        (470, 420, "L", 430, "Dremel 8250 (ghosted)", "held by its 3/4\"-12 thread"),
        (783, 600, "L", 570, "Return-spring pin", "one spring per side"),
        (795, 850, "L", 710, "Stop finger", "hits top, depth and\nbottom hard stops"),
        (520, 1010, "L", 880, "Clamp P16 + bushing P17", "swap bushing → solder iron"),
        (1090, 470, "R", 330, "Handwheel, R 60 mm", "mounts left or right"),
        (870, 470, "R", 450, "Twin pinions m 3, z 18", "hex phases them: 60° = 3 teeth"),
        (900, 560, "R", 570, "4 flanged hex bearings", "standard FRC parts"),
        (1060, 598, "R", 690, "½\" hex shaft", "no keys, no set screws"),
        (915, 1060, "R", 900, "Depth stop, 0–48 mm", "T-nut in the column slot"),
        (880, 960, "R", 1020, "2020 aluminium column", "standard extrusion"),
        (830, 1185, "R", 1140, "Printed column socket", "anchored into the base"),
    ], pt=7.2, cls="center", inset=0.15)
    # force path schematic: knob -> handwheel -> shaft -> pinion -> rack -> bit
    force = f'''<svg viewBox="0 0 400 158" class="sch" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI">
<defs><marker id="fa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{ACC}"/></marker>
<marker id="fk" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="{MUTE}"/></marker></defs>
<circle cx="110" cy="75" r="60" fill="none" stroke="#c7ccd2" stroke-width="1.5" stroke-dasharray="4 3"/>
<line x1="110" y1="75" x2="110" y2="15" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
<circle cx="110" cy="15" r="8" fill="{INK}"/>
<line x1="80" y1="15" x2="101" y2="15" stroke="{ACC}" stroke-width="3" marker-end="url(#fa)"/>
<text x="10" y="12" font-size="10" font-weight="700" fill="{ACC}">150 N</text><text x="10" y="24" font-size="8" fill="{MUTE}">on the knob</text>
<circle cx="110" cy="75" r="27" fill="#f6b48a" stroke="{ACC}" stroke-width="2"/>
<polygon points="110,67 117,71 117,79 110,83 103,79 103,71" fill="{INK}"/>
<line x1="110" y1="75" x2="137" y2="75" stroke="{INK}" stroke-width="1"/>
<text x="118" y="70" font-size="8" fill="{INK}">r 27</text>
<text x="118" y="42" font-size="8" fill="{INK}">R 60</text>
<rect x="137" y="10" width="14" height="130" fill="{ACC}"/>
<g fill="{ACC}">{"".join(f'<rect x="133" y="{14+i*10.5}" width="5" height="5"/>' for i in range(12))}</g>
<line x1="165" y1="100" x2="165" y2="135" stroke="{ACC}" stroke-width="3" marker-end="url(#fa)"/>
<text x="172" y="118" font-size="10" font-weight="700" fill="{ACC}">333 N</text><text x="172" y="130" font-size="8" fill="{MUTE}">at the bit</text>
<text x="230" y="30" font-size="9" font-weight="700" fill="{INK}">F<tspan font-size="7" dy="2">bit</tspan><tspan dy="-2"> = F</tspan><tspan font-size="7" dy="2">knob</tspan><tspan dy="-2"> · R / r</tspan></text>
<text x="230" y="44" font-size="9" fill="{INK}">= 150 · 60 / 27 = 333 N</text>
<text x="230" y="66" font-size="9" font-weight="700" fill="{INK}">s = π · d<tspan font-size="7" dy="2">p</tspan><tspan dy="-2"> · θ / 360°</tspan></text>
<text x="230" y="80" font-size="9" fill="{INK}">60 mm → θ = 127°</text>
<text x="230" y="102" font-size="9" font-weight="700" fill="{INK}">σ = W<tspan font-size="7" dy="2">t</tspan><tspan dy="-2"> / (b · m · Y)</tspan></text>
<text x="230" y="116" font-size="9" fill="{INK}">= 333 / (25 · 3 · 0.309)</text>
<text x="230" y="130" font-size="9" fill="{INK}">= 14.4 MPa &lt; 15 MPa (PLA)</text>
</svg>'''
    stops = f'''<svg viewBox="0 0 400 158" class="sch" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI">
<defs><marker id="sa" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="{INK}"/></marker></defs>
<rect x="120" y="6" width="16" height="140" fill="#b7bcc3"/>
<rect x="104" y="10" width="48" height="12" fill="{INK}"/><text x="160" y="20" font-size="9" font-weight="700" fill="{INK}">Head = top stop</text><text x="160" y="31" font-size="8" fill="{MUTE}">home position, spring-loaded</text>
<rect x="104" y="80" width="48" height="12" fill="{ACC}"/><text x="160" y="88" font-size="9" font-weight="700" fill="{ACC}">Depth block, 0–48 mm</text><text x="160" y="99" font-size="8" fill="{MUTE}">slides on the column, locks with a T-nut</text>
<rect x="100" y="132" width="56" height="14" fill="{INK}"/><text x="160" y="141" font-size="9" font-weight="700" fill="{INK}">Socket = bottom stop</text><text x="160" y="152" font-size="8" fill="{MUTE}">hard limit at 60 mm</text>
<rect x="60" y="24" width="38" height="16" rx="2" fill="#4a515b"/><text x="58" y="36" font-size="8" text-anchor="end" fill="{MUTE}">finger</text>
<line x1="79" y1="44" x2="79" y2="76" stroke="{INK}" stroke-width="1.5" marker-end="url(#sa)" stroke-dasharray="3 2"/>
<line x1="30" y1="24" x2="30" y2="132" stroke="{INK}" stroke-width="1.5" marker-start="url(#sa)" marker-end="url(#sa)"/>
<text x="24" y="82" font-size="9" font-weight="700" fill="{INK}" text-anchor="middle" transform="rotate(-90 24 82)">60 mm stroke</text>
</svg>'''
    return f'''
<section class="page">
  {header("Engineering design features · Mechanism", "Feed, return &amp; transmission", 3)}
  {fig}
  <div class="cap center">Cut-away CAD render: right half of the head, right side cover and collar removed; handwheel and tool shown transparent.</div>
  <div class="g3">
    <div><h3 class="rule">Mechanical transmission</h3><p>The handwheel turns a ½" hex shaft carried by four flanged hex bearings. Two identical pinions (m 3, z 18) sit on the shaft; 60° of hex equals exactly 3 teeth, so both pinions are phased automatically. The centre distance is opened by 0.34 mm to give 0.25 mm of backlash; the CAD shows 0.118 mm per flank over the whole stroke.</p></div>
    <div><h3 class="rule">Feed &amp; return</h3><p>One handwheel turn moves the slider π·54 = 169.6 mm, so the 60 mm stroke takes 127°. A finger on the slider meets three hard stops: the head (top), the adjustable block on the column (depth, 0–48 mm) and the socket (bottom, 60 mm). One extension spring per side hangs from a fixed M3 pin and lifts the slider back when the handwheel is released.</p></div>
    <div><h3 class="rule">Standard commercial parts</h3><p>MGN9 rail and MGN9H carriage, 2020 aluminium extrusion, ½" FRC hex shaft and flanged hex bearings, M3–M5 screws ≤ 20 mm, M3 heat-set inserts, M5 T-nuts and kit extension springs. The tool itself is an unmodified Dremel 8250.</p></div>
  </div>
  <div class="kpis">
    <div><b>169.6<small>mm/rev</small></b><span>travel per handwheel turn<br>s = π · d<sub>p</sub> = π · 54 mm</span></div>
    <div><b>2.22<small>×</small></b><span>mechanical advantage<br>R / r = 60 / 27 mm</span></div>
    <div><b>14.4<small>MPa</small></b><span>tooth bending stress (Lewis), 333 N on one pinion · PLA limit 15 MPa</span></div>
    <div><b>≈ 7<small>n</small></b><span>safety factor of the hex shaft (von Mises, Al 6061-T6 case)</span></div>
    <div><b>0<small>clashes</small></b><span>solid–solid interference check at 7 positions, 0–60 mm</span></div>
  </div>
  <div class="g2" style="grid-template-columns: 1fr 1fr; margin-top:3mm">
    <div class="schbox"><div class="cap-t">Feed: force path &amp; kinematics</div>{force}</div>
    <div class="schbox"><div class="cap-t">Stops: three hard limits</div>{stops}</div>
  </div>
  {footer(3)}
</section>'''


# ================================================================== PAGE 4 — injection moulding
def page4():
    wheel = callouts("wheel_back.png", 122, [
        (335, 345, "L", 60, "Gusset", "spoke–hub joint"),
        (225, 384, "L", 250, "Centre rib 1.8 mm", "60 % of the 3 mm wall"),
        (185, 432, "L", 470, "U-section spoke", "uniform 3 mm walls"),
        (60, 378, "L", 680, "Knob boss, wall 2.5", "moulded-in M5 nut"),
        (640, 400, "R", 420, "Hub: 2 rings + 6 ribs", "rib = 50–60 % of wall"),
        (520, 440, "R", 540, "Hex bore", "½\" hex, moulded"),
        (575, 545, "R", 680, "R 3 fillet at spoke root", "R 1 on hand edges"),
    ], pt=7, tag="CAD · production intent · PA6-GF30", inset=0.35)
    gear = callouts("gear.png", 64, [
        (420, 52, "R", 60, "Root fillet", "R 1.1 (0.38·m)"),
        (520, 145, "R", 280, "Ribbed web 5 mm", "6 ribs × 3 mm"),
        (430, 235, "R", 500, "Moulded hex", "no set screw"),
    ], pt=6.6, tag="CAD · POM", inset=0.1)
    rack = callouts("rack_crop.png", 64, [
        (40, 90, "L", 190, "Root fillet", "R 1.1"),
        (140, 300, "L", 330, "Wall 3 mm", "under root"),
        (258, 140, "R", 100, "Boss Ø 7", "wall 1.5 mm"),
        (255, 310, "R", 300, "Cored pocket", "uniform wall"),
        (185, 455, "R", 500, "Cross wall", "= 2 mm rib"),
    ], pt=6.6, tag="CAD · POM", inset=0.0)
    rules = [
        ("Uniform wall", "3 mm spoke walls, 6 mm gear rim, 5 mm web: no section above 1.5× nominal, so no sink marks or voids."),
        ("Ribs", "50–60 % of the wall they stiffen, height ≤ 3× thickness (spoke, hub, gear web, rack walls)."),
        ("Bosses", "Wall 1.5–2.5 mm, tied to walls with ribs; moulded-in M5 nuts and M3 inserts."),
        ("Gussets", "Triangular gussets where each spoke meets the hub ring."),
        ("Fillets", "R 0.38·m at tooth roots, R 3 at the spoke root, R 1 on hand-contact edges."),
        ("Draft", "1–1.5° on webs, hubs and pockets; gear teeth at 0° in a polished cavity."),
        ("Gates &amp; vents", "3 pin gates at 120° on the gear web; 0.015–0.02 mm vents at tooth tips."),
        ("Drop-in fit", "Same tooth profile and interfaces as the printed part, so moulded parts fit the assembly."),
    ]
    rt = "".join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rules)
    sink = f'''<svg viewBox="0 0 300 120" class="sink" xmlns="http://www.w3.org/2000/svg">
      <defs><pattern id="hp" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="{ACC}" stroke-width="2.2"/></pattern></defs>
      <text x="70" y="12" font-size="10" font-weight="700" text-anchor="middle" font-family="Segoe UI" fill="#b3261e">✕ Solid section</text>
      <path d="M10,30 L130,30 L130,95 Q70,88 10,95 Z" fill="url(#hp)" stroke="{INK}" stroke-width="1.5"/>
      <path d="M45,92 Q70,84 95,92" fill="none" stroke="#b3261e" stroke-width="1.5" stroke-dasharray="3 2"/>
      <text x="70" y="112" font-size="8.5" text-anchor="middle" font-family="Segoe UI" fill="{MUTE}">sink mark, voids, long cooling</text>
      <text x="230" y="12" font-size="10" font-weight="700" text-anchor="middle" font-family="Segoe UI" fill="#1e7a46">✓ Cored + ribbed</text>
      <path d="M170,30 L290,30 L290,95 L282,95 L282,38 L234,38 L234,95 L226,95 L226,38 L178,38 L178,95 L170,95 Z" fill="url(#hp)" stroke="{INK}" stroke-width="1.5"/>
      <text x="230" y="112" font-size="8.5" text-anchor="middle" font-family="Segoe UI" fill="{MUTE}">uniform t, rib ≈ 0.6 t</text></svg>'''
    return f'''
<section class="page">
  {header("Engineering design features · Plastic part design", "Designed for injection moulding", 4)}
  <p class="intro">The prototype is printed, so its parts are solid. The parts that would be moulded first in production already have their moulded geometry defined: pinion and rack in <b>POM</b> (low friction, self-lubricating), handwheel in <b>PA6-GF30</b> (stiff, tough). The renders below are those production-intent versions; their tooth profiles and interfaces match the printed parts.</p>
  <div class="g2" style="grid-template-columns: 122mm 1fr; align-items:start; gap:4mm">
    <div><div class="cap-t">P13 handwheel · rear view</div>{wheel}</div>
    <div><div class="cap-t">P06 pinion</div>{gear}<div class="cap-t" style="margin-top:3mm">Wall-thickness rule</div>{sink}</div>
  </div>
  <div class="g2" style="grid-template-columns: 64mm 1fr; align-items:start; margin-top:3mm; gap:5mm">
    <div><div class="cap-t">P07 rack · rear view</div>{rack}</div>
    <div><table class="spec rules"><thead><tr><th>Guideline</th><th>How it is applied</th></tr></thead><tbody>{rt}</tbody></table>
      <h3 class="rule" style="margin-top:4mm">The same rules make a better print</h3>
      <div class="am">
        <div><b>Uniform walls</b><span>cool evenly: less warping on the printer, no sink marks in the mould.</span></div>
        <div><b>Ribs, not bulk</b><span>replace solid infill: less PLA and print time, same stiffness.</span></div>
        <div><b>Fillets</b><span>remove notches where layers would split under bending.</span></div>
        <div><b>Bosses</b><span>sized for M3 heat-set inserts today, moulded-in inserts tomorrow.</span></div>
      </div>
    </div>
  </div>
  {footer(4)}
</section>'''


# ================================================================== PAGE 5 — stability + DFM/DFA
def page5():
    g, d, h = 9.81, 0.120, 0.300
    k = g * d / h  # N of tipping force per kg
    def ftip(mass): return mass * k
    m1 = 5.0                 # measured total mass, kg
    m0 = m1 - (3.5 - 0.4)    # minus mortar: base 3.5 kg measured, printed shell ≈ 0.4 kg est.
    bm, bmk = m("base_mass", "≈ 5 kg", "est")
    # cross-section schematic
    sec = f'''<svg viewBox="0 0 420 215" class="xsec" xmlns="http://www.w3.org/2000/svg">
<defs>
 <pattern id="cem" width="9" height="9" patternUnits="userSpaceOnUse"><rect width="9" height="9" fill="#d9d4cb"/><circle cx="2" cy="3" r=".9" fill="#a59d90"/><circle cx="6.5" cy="7" r=".7" fill="#8f877b"/><circle cx="7" cy="2" r=".5" fill="#a59d90"/></pattern>
 <marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{ACC}"/></marker>
 <marker id="ak" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
 <marker id="d2" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="{MUTE}"/></marker>
</defs>
<rect x="0" y="0" width="420" height="215" fill="#fafafa"/>
<!-- bench -->
<rect x="10" y="176" width="400" height="8" fill="#c9b79c"/>
<!-- base shell + core -->
<rect x="40" y="146" width="300" height="30" rx="3" fill="#2b3038"/>
<rect x="44" y="150" width="292" height="22" fill="url(#cem)"/>
<line x1="140" y1="150" x2="140" y2="172" stroke="#2b3038" stroke-width="2.5"/>
<line x1="240" y1="150" x2="240" y2="172" stroke="#2b3038" stroke-width="2.5"/>
<!-- column + socket -->
<rect x="268" y="118" width="40" height="28" fill="#3d434c"/>
<rect x="281" y="20" width="14" height="98" fill="#8b9097"/>
<line x1="282" y1="146" x2="282" y2="168" stroke="#c0c4c9" stroke-width="2"/><line x1="294" y1="146" x2="294" y2="168" stroke="#c0c4c9" stroke-width="2"/>
<!-- head + tool -->
<rect x="196" y="48" width="86" height="52" rx="2" fill="#4a515b"/>
<rect x="150" y="26" width="34" height="92" rx="5" fill="#23272d"/>
<rect x="163" y="118" width="8" height="14" fill="#555"/>
<!-- lateral force -->
<line x1="110" y1="70" x2="147" y2="70" stroke="{ACC}" stroke-width="3" marker-end="url(#ah)"/>
<text x="62" y="66" font-size="10" font-weight="700" fill="{ACC}" font-family="Segoe UI">F lateral</text>
<!-- CG -->
<circle cx="190" cy="161" r="6" fill="#fff" stroke="{INK}" stroke-width="1.5"/><path d="M190,155 A6,6 0 0 1 196,161 L190,161 Z M190,167 A6,6 0 0 1 184,161 L190,161 Z" fill="{INK}"/>
<line x1="190" y1="167" x2="190" y2="205" stroke="{INK}" stroke-width="2" marker-end="url(#ak)"/>
<text x="196" y="203" font-size="9.5" font-weight="700" fill="{INK}" font-family="Segoe UI">m·g</text>
<!-- tipping edge + d -->
<circle cx="340" cy="176" r="3.5" fill="{ACC}"/>
<text x="346" y="199" font-size="8.5" fill="{MUTE}" font-family="Segoe UI">tipping edge</text>
<line x1="190" y1="192" x2="340" y2="192" stroke="{MUTE}" stroke-width="1" marker-start="url(#d2)" marker-end="url(#d2)"/>
<text x="250" y="189" font-size="9" fill="{MUTE}" font-family="Segoe UI">d ≈ 120 mm</text>
<line x1="380" y1="70" x2="380" y2="176" stroke="{MUTE}" stroke-width="1" marker-start="url(#d2)" marker-end="url(#d2)"/>
<line x1="150" y1="70" x2="384" y2="70" stroke="{MUTE}" stroke-width=".6" stroke-dasharray="3 3"/>
<text x="376" y="126" font-size="9" text-anchor="end" fill="{MUTE}" font-family="Segoe UI">h ≈ 300</text>
<!-- labels -->
<text x="40" y="128" font-size="9.5" font-weight="700" fill="{INK}" font-family="Segoe UI">Cement-mortar core</text>
<line x1="70" y1="132" x2="90" y2="160" stroke="{INK}" stroke-width=".8"/>
<text x="198" y="114" font-size="9" fill="{INK}" font-family="Segoe UI">printed shell</text><line x1="225" y1="117" x2="238" y2="146" stroke="{INK}" stroke-width=".8"/>
<text x="10" y="212" font-size="8" fill="{MUTE}" font-family="Segoe UI">Schematic section, not to scale · bench clamped with two C-clamps</text>
</svg>'''
    # tipping force chart
    xs = [i * 0.5 for i in range(0, 17)]  # total mass 0..8 kg
    X = lambda mm: 34 + mm / 8 * 196
    Y = lambda f: 120 - f / 32 * 100
    line = " ".join(f"{X(v):.1f},{Y(ftip(v)):.1f}" for v in xs)
    grid = "".join(f'<line x1="34" x2="230" y1="{Y(f):.1f}" y2="{Y(f):.1f}" stroke="#e3e6ea"/><text x="29" y="{Y(f)+3:.1f}" font-size="8" text-anchor="end" fill="{MUTE}">{f}</text>' for f in (0, 10, 20, 30))
    xt = "".join(f'<text x="{X(v):.1f}" y="132" font-size="8" text-anchor="middle" fill="{MUTE}">{v}</text>' for v in (0, 2, 4, 6, 8))
    chart = f'''<svg viewBox="0 0 250 150" class="chart" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI">
{grid}{xt}
<polyline points="{line}" fill="none" stroke="{INK}" stroke-width="2"/>
<circle cx="{X(m0):.1f}" cy="{Y(ftip(m0)):.1f}" r="4" fill="#fff" stroke="{INK}" stroke-width="2"/>
<text x="{X(m0)+6:.1f}" y="{Y(ftip(m0))+12:.1f}" font-size="8.5" fill="{INK}"><tspan font-weight="700">{ftip(m0):.1f} N</tspan> empty shell</text>
<circle cx="{X(m1):.1f}" cy="{Y(ftip(m1)):.1f}" r="5" fill="{ACC}"/>
<text x="{X(m1)-4:.1f}" y="{Y(ftip(m1))+15:.1f}" font-size="8.5" text-anchor="end" fill="{INK}"><tspan font-weight="700">{ftip(m1):.1f} N</tspan> with mortar (measured)</text>
<text x="132" y="146" font-size="8.5" text-anchor="middle" fill="{MUTE}">total mass of the press, kg</text>
<text x="6" y="10" font-size="8.5" fill="{MUTE}">Tipping force F at h = 300 mm, N</text></svg>'''
    bp = photo("base")
    base_img = (f'<img src="{bp}"><span class="chip dark">Photograph · cement-filled base</span>' if bp else
                '<img src="img/base_photo.jpg"><span class="chip dark">Photograph · printed base, radial clamping slots</span>')
    props = [
        ("Mass", "3.5 kg base", f"Press 5.0 kg in total; the mortar adds ≈ 3.1 kg ({m0:.1f} → {m1:.1f} kg). For the same disturbing force the press accelerates {m1/m0:.1f}× less (a = F / m).", "meas", "Weighed on the prototype"),
        ("Stability", f"{ftip(m0):.1f} → {ftip(m1):.1f} N", f"Force to tip the press at 300 mm: F = m·g·d / h. Every extra kg of fill adds {k:.1f} N.", "calc", "Calc. on measured masses"),
        ("Stiffness", "Solid slab", "The core turns a thin printed shell into a thick, solid plate that does not flex. Column stiffness is set by the 2020 profile (0.12° under 50 N).", "calc", "Column calculated"),
        ("Damping", "Expected ↑", "Mortar and its interface with the shell dissipate vibration energy (friction between grains and at the shell wall). Not yet quantified.", "est", "Tap test planned"),
    ]
    ph = "".join(f'<div class="prop"><div class="pt">{a}</div><div class="pv">{b}</div><p>{c}</p><div class="pe">{badge(kk)} <span>{e}</span></div></div>' for a, b, c, kk, e in props)
    dfa = [("17", "printed part designs"), ("3", "screw sizes, M3–M5"), ("≤ 20", "mm, every screw"), ("0", "threads tapped in plastic"), ("14", "step assembly manual"), ("7", "positions clash-checked")]
    dh = "".join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in dfa)
    return f'''
<section class="page">
  {header("Structural stability &amp; vibration · DFM / DFA", "A heavy base, a simple build", 5)}
  <div class="g2" style="grid-template-columns: 1.1fr 1fr">
    <div>
      <p class="intro" style="margin-top:0">The base is a printed shell used as a <b>mould</b> and filled with cement mortar ({bm}, {"measured" if bmk == "meas" else "team estimate"}). The mass sits right under the work, low and wide, and the press is clamped to the bench.</p>
      {sec}
    </div>
    <div>
      <div class="photo-box">{base_img}</div>
      {chart}
    </div>
  </div>
  <div class="props">{ph}</div>
  <p class="note">Mass, stability, stiffness and damping are four different properties: only mass and tipping force are quantified here. Damping will be checked with a tap test (accelerometer on the base, decay with and without the core) once the base has cured. <b>In drilling:</b> less walking on the bench, less chatter at the bit entry, the handwheel can be pulled hard without lifting the press.</p>
  <div class="g2" style="grid-template-columns: 70mm 1fr; margin-top:3mm">
    <div class="fig" style="width:70mm"><span class="chip">CAD · exploded view</span><img src="img/exploded.png" style="width:100%"></div>
    <div>
      <h3 class="rule">Design for manufacturing &amp; assembly</h3>
      <div class="dfa">{dh}</div>
      <ul class="tight">
        <li><b>Additive manufacturing:</b> every part fits the bed of a Bambu Lab A2L; print orientation chosen to avoid supports, so the head is split into two halves.</li>
        <li><b>Fewer parts:</b> one hex shaft drives both pinions and the handwheel; the slider carries rail, racks, tool clamp and spring pins in one part.</li>
        <li><b>Assembly &amp; service:</b> heat-set inserts instead of tapped plastic, printed nut traps, any part reprintable from the STL set; gears and racks unbolt without touching the guide.</li>
        <li><b>Industrial scale:</b> moulded POM / PA6-GF30 parts (p. 4) and the metal V4: cast-iron base, cast-aluminium head, cut 1045 steel gears (tooth n ≈ 3.9).</li>
      </ul>
    </div>
  </div>
  {footer(5)}
</section>'''


# ================================================================== PAGE 6 — performance
def page6():
    bl, blk = m("backlash", "0.25 mm designed; 0.118 mm per flank in CAD", "cad")
    st, stk = m("stroke", "60 mm in 127° of handwheel turn", "calc")
    rf, rfk = m("return_force", "≥ 12 N target vs 10.5 N weight + friction", "calc")
    rows = [
        ("Full stroke", st, stk),
        ("Clash-free motion", "No interference at 0, 10 … 60 mm; only the stop finger touches its stops", "cad"),
        ("Backlash", bl, blk),
        ("Gear strength", "14.4 MPa per tooth, 333 N on one pinion (PLA limit 15 MPa)", "calc"),
        ("Shaft", "Safety factor ≈ 7 (von Mises)", "calc"),
        ("Guide load", "MGN9H moment 2–3 N·m in normal use; static factor 6–9", "calc"),
        ("Spring return", rf, rfk),
        ("Tipping resistance", "≈ 20 N at 300 mm with the mortar core (5.0 kg measured)", "calc"),
        ("Drilling, Dremel 8250", "Holes drilled in wood on the assembled prototype, fed with the handwheel", "test"),
        ("Brass heat-set inserts", "Soldering iron in bushing P17-C (three M5 set screws) presses inserts square and flush into printed parts", "test"),
    ]
    tr = "".join(f'<tr><td>{a}</td><td>{b}</td><td>{badge(k)}</td></tr>' for a, b, k in rows)
    tests = [("Full stroke by hand, springs off", "no hard spots", MEASURED["stroke"]),
             ("Play at the tool", "minimal", MEASURED["backlash"]),
             ("Spring return force at top", "≥ 12 N", MEASURED["return_force"]),
             ("Spindle squareness to table", "square + dial", MEASURED["squareness"]),
             ("20-cycle run", "no binding", MEASURED["cycles"]),
             ("Total mass", "weigh", "5.0 kg; base 3.5 kg")]
    th = "".join(f'<tr><td>{a}</td><td>{b}</td><td>{(v and "<b>"+v+"</b>") or "<span class=pend>pending</span>"}</td></tr>' for a, b, v in tests)
    op, ins = photo("operation"), photo("insert")
    if op and ins:
        opfig = (f'<div class="pair"><div class="photo-box tall"><img src="{op}"><span class="chip dark">Job 1 · drilling</span></div>'
                 f'<div class="photo-box tall"><img src="{ins}"><span class="chip dark">Job 2 · brass insert</span></div></div>')
    elif op:
        opfig = f'<div class="photo-box tall"><img src="{op}"><span class="chip dark">Photograph · drilling</span></div>'
    else:
        opfig = ('<div class="pair"><div class="photo-box tall"><img src="img/iron_photo.jpg"><span class="chip dark">Photograph · bushing on a 908S iron</span></div>'
                 '<div class="fig"><span class="chip">CAD · iron mounted</span><img src="img/iron.png" style="width:100%"></div></div>')
    strip_items = [("iron", "Iron mounted in the same clamp", "50% 68%"), ("strip_lower", "Guided feed lowers the insert", "50% 62%"),
                   ("strip_done", "Inserts set flush, ready for M3", "40% 55%"), ("strip_drill", "Dremel drilling, same press", "55% 55%")]
    sp = [(photo(k), t, pos) for k, t, pos in strip_items]
    strip = ('<div class="strip">' + "".join(f'<div><img src="{u}" style="object-position:{pos}"><span>{t}</span></div>' for u, t, pos in sp) + '</div>') if all(u for u, _, _ in sp) else ""
    return f'''
<section class="page">
  {header("Functional performance", "What it does, and how we know", 6)}
  <div class="g2" style="grid-template-columns: 1fr 78mm">
    <div>
      <table class="spec"><thead><tr><th>Capability</th><th>Result</th><th>Evidence</th></tr></thead><tbody>{tr}</tbody></table>
      <h3 class="rule" style="margin-top:4mm">Bench tests on the assembled prototype</h3>
      <table class="spec tests"><thead><tr><th>Test</th><th>Target</th><th>Result</th></tr></thead><tbody>{th}</tbody></table>
    </div>
    <div>
      {opfig}
      <h3 class="rule" style="margin-top:3mm">One press, two jobs</h3>
      <p><b>Drill the hole, then set the insert — on the same press.</b> The Dremel bushing P17 is swapped for a one-piece bushing that slides into the same clamp from below; three M5 set screws at 120° centre and lock the iron. The guided feed lowers the hot tip straight and the depth stop ends it flush, so brass inserts never go in crooked or too deep.</p>
      <h3 class="rule">Practical advantages</h3>
      <ul class="tight"><li>Linear guide + three hard stops: square holes at a repeatable depth.</li>
      <li>Both hands stay off the tool; the handwheel gives 2.22× the force of a direct push.</li>
      <li>The tool lifts itself out of the hole when the handwheel is released.</li></ul>
    </div>
  </div>
  {strip}
  <div class="steps">
    <div><b>01</b><i>Set the depth</i><span>Lower the bit to the work, slide the depth block up to the finger and lock its T-nut.</span></div>
    <div><b>02</b><i>Clamp the work</i><span>Radial slots in the base take clamps at any angle around the spindle.</span></div>
    <div><b>03</b><i>Feed with the handwheel</i><span>169.6 mm per turn, 2.22× force; the block stops the bit at the set depth.</span></div>
    <div><b>04</b><i>Release</i><span>The springs lift the tool clear of the hole and back to the top stop.</span></div>
  </div>
  <div class="road">
    <div class="rs"><b>V1</b><span>Concept CAD</span></div>
    <div class="rs"><b>V2</b><span>Lever + slot, printed. Slot wall failed</span></div>
    <div class="rs on"><b>V3 · AXIS-60</b><span>Twin rack &amp; pinion, MGN9H, printed prototype</span></div>
    <div class="rs v4"><img src="img/v4_hero.png"><div><b>V4 · industrial</b><span>Cast-iron base, cast-Al head, cut steel gears, MGN12H</span></div></div>
  </div>
  {footer(6)}
</section>'''


CSS = r"""
@page { size: A4; margin: 0 }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact }
html, body { margin: 0; padding: 0; background: #888 }
body { font-family: 'Segoe UI', sans-serif; color: #16191d; font-size: 8.6pt; line-height: 1.38 }
.page { width: 210mm; height: 297mm; background: #fff; position: relative; overflow: hidden; padding: 13mm 14mm 16mm; page-break-after: always; margin: 0 auto }
h1, h2, h3, .kick, .pnum, .sv, .kpis b, .dfa b, .pv, .an, .rs b { font-family: 'Bahnschrift', 'Segoe UI', sans-serif }
h2 { font-size: 21pt; margin: 0; font-weight: 700; letter-spacing: -.2pt; line-height: 1.05 }
h3 { font-size: 10.5pt; margin: 3mm 0 1.2mm; font-weight: 700 }
h3.rule { border-top: 2px solid #16191d; padding-top: 1.6mm; margin-top: 2mm }
p { margin: 0 0 1.6mm }
ul { margin: 0; padding-left: 4mm } li { margin-bottom: 1mm }
ul.tight li { margin-bottom: .6mm }
.kick { font-size: 7.6pt; letter-spacing: 1.6pt; text-transform: uppercase; color: #ee6a1f; font-weight: 700 }
.ph { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2.5px solid #16191d; padding-bottom: 2.5mm; margin-bottom: 4mm }
.pnum { font-size: 34pt; font-weight: 700; color: #ee6a1f; line-height: .9 }
.pf { position: absolute; left: 14mm; right: 14mm; bottom: 8mm; display: flex; justify-content: space-between; font-size: 6.8pt; color: #5d6673; border-top: 1px solid #d9dde2; padding-top: 1.8mm }
.pf b { color: #ee6a1f }
.g2 { display: grid; gap: 6mm } .g3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6mm }
.fig { position: relative } .fig svg { width: 100%; display: block } .fig.center { margin: 0 auto }
.chip { position: absolute; top: 0; left: 0; font-size: 6pt; letter-spacing: .6pt; text-transform: uppercase; font-weight: 700; background: #eef0f2; color: #5d6673; padding: .6mm 1.6mm; border-radius: 1mm; z-index: 2 }
.chip.dark { background: rgba(22,25,29,.82); color: #fff; top: 2mm; left: 2mm }
.cap { font-size: 7pt; color: #5d6673; margin-top: 1mm } .cap.center { text-align: center }
.cap-t { font-family: 'Bahnschrift'; font-size: 7.4pt; letter-spacing: 1.2pt; text-transform: uppercase; color: #ee6a1f; font-weight: 700; margin-bottom: 1mm }
.intro { font-size: 8.8pt; margin: 0 0 3mm }
.b { display: inline-block; font-size: 6.2pt; font-weight: 700; padding: .2mm 1.4mm; border-radius: 2.5mm; border: 1px solid; white-space: nowrap; letter-spacing: .2pt }
.b-meas { color: #fff; background: #1e7a46; border-color: #1e7a46 } .b-test { color: #1e7a46; border-color: #1e7a46; background: #e8f5ed }
.b-mfr { color: #1f5fa8; border-color: #1f5fa8; background: #eaf1fa } .b-cad { color: #3f4650; border-color: #8a929c; background: #f2f3f5 }
.b-calc { color: #6a3fb0; border-color: #6a3fb0; background: #f2edfa } .b-est { color: #b35400; border-color: #e08a3c; background: #fdf1e6 }
table { border-collapse: collapse; width: 100% }
table.spec th { text-align: left; font-size: 6.6pt; letter-spacing: 1pt; text-transform: uppercase; color: #5d6673; border-bottom: 1.5px solid #16191d; padding: 1mm 1.5mm }
table.spec td { border-bottom: 1px solid #e3e6ea; padding: .85mm 1.5mm; vertical-align: top; font-size: 7.7pt; line-height: 1.3 }
table.spec td:first-child { font-weight: 700; width: 30% } table.spec td:last-child { text-align: right; width: 19mm }
table.spec tbody tr:nth-child(even) td { background: #f8f9fa }
table.rules td:first-child { width: 22mm } table.rules td:last-child { text-align: left; width: auto }
table.tests td:last-child { width: 26mm }
.pend { color: #b35400; font-style: italic; font-size: 7.4pt }
.legend { font-size: 6.8pt; color: #5d6673; margin-top: 2mm; line-height: 2 }
.legend .b { margin-left: 1.5mm }
.dimcol { padding-top: 1mm }
/* cover */
.cover { padding: 0 }
.cv-top { position: relative; height: 168mm; background: radial-gradient(ellipse at 72% 45%, #ffffff 0%, #eef0f2 45%, #d9dde2 100%); overflow: hidden }
.cv-top::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 92mm; background: #16191d }
.cv-top::after { content: ""; position: absolute; left: 92mm; top: 0; bottom: 0; width: 2.2mm; background: #ee6a1f }
.cv-brand { position: absolute; left: 14mm; top: 12mm; display: flex; gap: 3mm; align-items: center; color: #c7ccd2; font-size: 7pt; line-height: 1.4; z-index: 3 }
.cv-brand b { color: #fff; letter-spacing: 1.5pt; font-family: 'Bahnschrift' }
.logo { width: 13mm; height: 13mm }
.cv-left { position: absolute; left: 14mm; top: 52mm; width: 72mm; color: #fff; z-index: 3 }
.cv-left h1 { font-size: 50pt; line-height: .95; margin: 2mm 0 4mm; font-weight: 700; letter-spacing: -1pt }
.cv-left h1 span { color: #ee6a1f }
.lead { font-size: 10pt; color: #dfe3e8; line-height: 1.45 }
.cv-gh { display: block; margin-top: 4mm; color: #ee6a1f; text-decoration: none; font-size: 7.6pt; border: .4mm solid #ee6a1f; border-radius: 1.5mm; padding: 1.6mm 2.6mm; width: max-content }
.cv-gh b { display: block; color: #fff; font-size: 7pt; letter-spacing: .4pt; text-transform: uppercase; margin-bottom: .4mm }
a.gh { color: #ee6a1f; text-decoration: none; font-weight: 600 }
.team { margin-top: 10mm; font-size: 7.6pt; color: #9aa3ad; border-left: 2px solid #ee6a1f; padding-left: 3mm; line-height: 1.6 }
.cv-hero { position: absolute; left: 96mm; right: 0; top: 4mm; bottom: 0 }
.hero-img { position: absolute; height: 158mm; right: 4mm; bottom: 2mm }
.hero-chip { left: auto !important; right: 4mm; top: auto !important; bottom: 3mm }
.hero-photo { position: absolute; inset: 0 } .hero-photo img { width: 100%; height: 100%; object-fit: cover; object-position: 50% 62% }
.hero-tag { position: absolute; right: 5mm; top: 5mm; background: #ee6a1f; color: #fff; border-radius: 50%; width: 25mm; height: 25mm; display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: 'Bahnschrift'; box-shadow: 0 1mm 3mm rgba(0,0,0,.3); z-index: 3 }
.hero-tag b { font-size: 15pt; line-height: 1 } .hero-tag span { font-size: 8pt; letter-spacing: .5pt; text-transform: uppercase }
.hero-inset { position: absolute; right: 5mm; bottom: 5mm; width: 46mm; background: #16191d; color: #fff; border-radius: 2mm; overflow: hidden; box-shadow: 0 1mm 4mm rgba(0,0,0,.35); z-index: 3; border: .6mm solid #ee6a1f }
.hero-inset img { width: 100%; height: 34mm; object-fit: cover; object-position: 50% 70%; display: block }
.hero-inset div { padding: 1.6mm 2.2mm 2mm } .hero-inset b { display: block; font-family: 'Bahnschrift'; font-size: 8.6pt; color: #ee6a1f } .hero-inset span { font-size: 7pt; line-height: 1.25; display: block }
.hot { position: absolute; display: flex; align-items: center; gap: 1.5mm; transform: translate(-1.6mm, -50%) }
.hot.flip { flex-direction: row-reverse; transform: translate(calc(-100% + 1.6mm), -50%) }
.hot i { width: 3.2mm; height: 3.2mm; border-radius: 50%; background: #ee6a1f; border: .7mm solid #fff; box-shadow: 0 0 0 .5mm rgba(238,106,31,.35) }
.hot span { background: #16191d; color: #fff; font-size: 6.8pt; font-weight: 700; padding: .7mm 2mm; border-radius: 1mm; white-space: nowrap }
.stats { display: grid; grid-template-columns: repeat(5, 1fr); background: #ee6a1f; color: #fff }
.st { padding: 3mm 4mm 2.6mm; border-right: 1px solid rgba(255,255,255,.35); position: relative }
.st:last-child { border-right: 0 }
.sv { font-size: 21pt; font-weight: 700; line-height: 1 } .sv small { font-size: 9pt; margin-left: .8mm }
.sl { font-size: 7pt; margin-top: .8mm; line-height: 1.25 } .ss { position: absolute; right: 2.5mm; top: 2mm; font-size: 5.6pt; opacity: .8; letter-spacing: .5pt; text-transform: uppercase }
.cv-body { display: grid; grid-template-columns: 62mm 1fr; gap: 7mm; padding: 4mm 14mm 0 }
.cv-body h3 { margin-top: 2.5mm; font-size: 9.6pt; color: #16191d; text-transform: uppercase; letter-spacing: 1pt }
.cv-body p, .cv-body li { font-size: 8pt }
.advs { display: grid; grid-template-columns: 1fr 1fr; gap: 2.4mm 5mm }
.adv { display: flex; gap: 2.4mm } .adv b { font-size: 8.6pt } .adv p { font-size: 7.7pt; color: #3f4650; margin: .3mm 0 0 }
.an { font-size: 14pt; font-weight: 700; color: #ee6a1f; line-height: 1; min-width: 8mm }
/* comparison */
.cmp { margin-top: 4mm; background: #16191d; color: #fff; border-radius: 2mm; padding: 3.5mm 5mm }
.cmp-h { display: flex; justify-content: space-between; align-items: baseline; gap: 4mm } .cmp-h h3 { margin: 0 0 1.5mm; color: #fff } .cmp-h p { font-size: 6.8pt; color: #9aa3ad; margin: 0 }
.cmp th { text-align: left; font-size: 6.6pt; letter-spacing: 1pt; text-transform: uppercase; color: #9aa3ad; padding: .8mm 2mm; border-bottom: 1px solid #3a4049 }
.cmp td { padding: .9mm 2mm; border-bottom: 1px solid #2a2f36; font-size: 7.8pt; color: #c7ccd2 }
.cmp td:first-child { font-weight: 700; color: #fff; width: 22mm }
.cmp .us { color: #fff; font-weight: 600 } .cmp th.us { color: #ee6a1f }
.cmp td.us::before { content: "✓ "; color: #ee6a1f; font-weight: 700 }
/* kpis */
.kpis { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0; margin-top: 4mm; background: #f2f3f5; border-radius: 2mm; padding: 3mm 2mm }
.kpis div { padding: 0 3mm; border-right: 1px solid #d9dde2 } .kpis div:last-child { border: 0 }
.kpis b { font-size: 18pt; display: block; line-height: 1.05 } .kpis b small { font-size: 8pt; color: #ee6a1f; margin-left: .8mm }
.kpis span { font-size: 6.8pt; color: #5d6673; line-height: 1.3; display: block; margin-top: .8mm }
/* p4 */
.sink { width: 100%; display: block; margin-top: 1mm }
.am { display: grid; grid-template-columns: 1fr 1fr; gap: 2mm }
.am div { background: #f5f6f7; border-left: 3px solid #ee6a1f; padding: 1.6mm 2.4mm; border-radius: 0 1.5mm 1.5mm 0 }
.am b { display: block; font-size: 8.2pt } .am span { font-size: 7.2pt; color: #3f4650 }
.schbox { background: #fafbfc; border: 1px solid #e3e6ea; border-radius: 2mm; padding: 2.5mm 3mm 1.5mm }
.sch { width: 100%; display: block }
.steps { position: absolute; left: 14mm; right: 14mm; bottom: 41mm; display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm }
.steps div { border-top: 3px solid #16191d; padding-top: 1.8mm } .steps b { font-family: 'Bahnschrift'; font-size: 16pt; color: #ee6a1f; display: block; line-height: 1 }
.steps i { font-style: normal; font-weight: 700; font-size: 8.4pt; display: block; margin: .6mm 0 .4mm } .steps span { font-size: 7.3pt; color: #3f4650 }
/* p5 */
.xsec { width: 100%; display: block; border-radius: 1.5mm }
.photo-box { position: relative; border-radius: 1.5mm; overflow: hidden; height: 44mm } .photo-box img { width: 100%; height: 100%; object-fit: cover; display: block }
.photo-box.tall { height: 84mm }
.strip { position: absolute; left: 14mm; right: 14mm; bottom: 70mm; display: grid; grid-template-columns: repeat(4, 1fr); gap: 2mm }
.strip div { position: relative; height: 27mm; border-radius: 1.5mm; overflow: hidden } .strip img { width: 100%; height: 100%; object-fit: cover; display: block }
.strip span { position: absolute; left: 0; right: 0; bottom: 0; background: linear-gradient(transparent, rgba(22,25,29,.88)); color: #fff; font-size: 6.8pt; font-weight: 700; padding: 3mm 2mm 1.4mm }
.chart { width: 100%; display: block; margin-top: 1.5mm }
.props { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin-top: 3mm }
.prop { border-top: 3px solid #ee6a1f; background: #f5f6f7; padding: 2mm 2.5mm 2.2mm; border-radius: 0 0 1.5mm 1.5mm }
.pt { font-size: 6.6pt; letter-spacing: 1.2pt; text-transform: uppercase; color: #5d6673; font-weight: 700 }
.pv { font-size: 13pt; font-weight: 700; margin: .4mm 0 1mm } .prop p { font-size: 7.2pt; color: #3f4650; line-height: 1.3 }
.pe { font-size: 6.4pt; color: #5d6673 }
.note { font-size: 7.4pt; color: #3f4650; margin-top: 2.5mm; border-left: 2px solid #ee6a1f; padding-left: 2.5mm }
.dfa { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5mm; margin: 1mm 0 2mm }
.dfa div { background: #16191d; color: #fff; border-radius: 1.5mm; padding: 1.4mm 2.2mm } .dfa b { font-size: 14pt; color: #ee6a1f; display: block; line-height: 1 } .dfa span { font-size: 6.6pt; color: #c7ccd2 }
/* p6 */
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 2mm; align-items: end }
.road { position: absolute; left: 14mm; right: 14mm; bottom: 15mm; display: grid; grid-template-columns: 1fr 1.3fr 1.6fr 2.2fr; gap: 2mm }
.rs { background: #f2f3f5; border-radius: 1.5mm; padding: 2mm 3mm; font-size: 7pt; color: #5d6673; position: relative }
.rs b { display: block; font-size: 10pt; color: #16191d }
.rs.on { background: #ee6a1f; color: #fff } .rs.on b { color: #fff }
.rs.v4 { display: flex; gap: 2mm; align-items: center; background: #16191d; color: #c7ccd2 } .rs.v4 b { color: #fff } .rs.v4 img { height: 17mm }
@media screen { .page { margin: 8mm auto; box-shadow: 0 2mm 8mm rgba(0,0,0,.3) } }
"""


def build():
    doc = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>AXIS-60 Technical Catalog</title>'
           f'<style>{CSS}</style></head><body>{page1()}{page2()}{page3()}{page4()}{page5()}{page6()}</body></html>')
    OUT_HTML.write_text(doc, encoding="utf-8")
    print("HTML ->", OUT_HTML)
    browsers = [shutil.which("chrome"), shutil.which("msedge"),
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                "/usr/bin/chromium", "/usr/bin/google-chrome"]
    exe = next((b for b in browsers if b and os.path.exists(b)), None)
    if not exe:
        print("No Chrome/Edge found; open catalog.html and print to PDF.")
        return
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()], check=True, capture_output=True)
    print("PDF  ->", OUT_PDF)


if __name__ == "__main__":
    build()
