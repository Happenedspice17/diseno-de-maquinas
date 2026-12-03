"""Planos 2D por pieza (tercer ángulo): 3 vistas con cotas generales + tabla de cotas críticas."""
import os, sys, subprocess, math
sys.path.insert(0, os.path.dirname(__file__))
import cadquery as cq
from cadquery.occ_impl.exporters.svg import getSVG
from PIL import Image, ImageChops
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import prensa_c2 as pc

TMP = "/tmp/claude-0/-home-claude/10982969-e64d-5b1e-9234-6ec270975d73/scratchpad/planos"
os.makedirs(TMP, exist_ok=True)
OUT = "/home/claude/prensa/out/Planos_V3_C2.pdf"
fixed, moving, _ = pc.build()
allp = dict(fixed); allp.update(moving(0))

GEN = "Tolerancias generales FDM: ±0.2 mm lineales; barrenos para tornillo +0.3; cajas +0.5; inserto M3 Ø4.1; " \
      "alojamiento de balero Ø28.53 a presión; hex 13.0 entre caras. Cotas en mm. Material V3: PLA."
PARTS = [
 ("P01", "Cabezal, mitad derecha (P02 = espejo)", "cabezal_der", "1+1", [
   ("Envolvente de cada mitad", "44 × 64 × 140", "±0.2"),
   ("Eje del piñón desde la cara frontal (Y 63)", "22.34", "±0.1 (fija el juego entre dientes)"),
   ("Eje del piñón desde la cara inferior", "70.0", "±0.1"),
   ("Alojamiento del balero interior", "Ø28.53 × 6.35", "+0 / −0.05 (a presión); coaxial con P03 ≤ 0.1"),
   ("Bolsa del piñón (X 13–45, Z 165–235)", "70 alto, holgura radial ≥ 2", "±0.3"),
   ("Bolsa del perfil 2020", "20.4 × 22 (abierta atrás)", "+0.2 / 0"),
   ("Insertos M3 placa del carro (X ±9, Z 168 / 232)", "Ø4.1 × 9", "posición ±0.1"),
   ("Insertos M3 tapa (cara X 44)", "Ø4.1 × 10, 4 pzas", "posición ±0.15"),
   ("Unión de mitades", "4 × M3×20, canal Ø6.5", "—")]),
 ("P03", "Tapa lateral derecha (P04 = espejo)", "tapa_lat_der", "1+1", [
   ("Espesor de la tapa", "10", "±0.1"),
   ("Alojamiento del balero exterior", "Ø28.53 × 6.35", "+0 / −0.05; coaxial con P01 ≤ 0.1"),
   ("Paso del eje", "Ø16.5", "±0.3"),
   ("Barrenos M3×16 con caja", "Ø3.3 / Ø6 × 3", "posición ±0.15 (coincide con insertos de P01)"),
   ("Perno de resorte superior", "Ø3.3 en Z 210 (único), M3×12; realce exterior Ø10 × 2; tuerca M3 hex 5.8 × 2.7 en la cara interior; horquilla maciza", "±0.2")]),
 ("P05", "Placa del carro MGN9H", "placa_carro", "1", [
   ("Envolvente", "27.6 × 8 × 80", "±0.2"),
   ("Patrón del carro MGN9H", "15 × 16, Ø3.3 con caja Ø6 × 3", "±0.1 (patrón del carro)"),
   ("Barrenos al cabezal", "X ±9, Z ±32 del eje; Ø3.3, caja Ø6 × 3.2", "±0.1"),
   ("Planitud de las caras", "—", "≤ 0.1")]),
 ("P06", "Piñón m 3, z 18, b 25, 20° (×2)", "pinon_der", "2", [
   ("Diámetro exterior / primitivo / raíz", "60.0 / 54.0 / 46.5", "exterior ±0.1"),
   ("Ancho de cara", "25", "±0.2"),
   ("Barreno hex (entre caras)", "13.0", "+0.1 / −0.1 (el FDM cierra ≈ 0.1–0.2)"),
   ("Paso circular", "9.425", "error de perfil ≤ 0.1"),
   ("Marca de fase", "Ø2 × 0.6 en un diente", "—")]),
 ("P07", "Cremallera m 3, 11 dientes, b 25 (×2)", "cremallera_der", "2", [
   ("Largo / ancho / alto", "111.7 / 25 / 16", "±0.2"),
   ("Paso", "9.425", "acumulado ≤ 0.1 en 11 dientes"),
   ("Línea de paso a la cara de apoyo", "13.0", "±0.1 (paralelismo ≤ 0.1)"),
   ("Insertos M3", "Ø4.1 × 8 en z 12 / 37 / 70 / 95", "±0.1")]),
 ("P08", "Deslizador", "deslizador", "1", [
   ("Envolvente", "108 × 23 × 210 (cuerpo de 16 mm, Y 29–45; el resto son horquillas y bloque del montaje)", "±0.2"),
   ("Planitud de la cara del riel", "—", "≤ 0.1 en 200 mm"),
   ("Insertos del riel MGN9", "10 × Ø4.1 × 8, paso 20", "posición ±0.1"),
   ("Ranuras de cremallera", "3.3 × 7.3 (±2 mm), 4 por lado", "±0.2"),
   ("Barrenos de acceso a P05", "Ø7, X ±9, Z 168 / 232", "±0.3"),
   ("Montaje del Dremel", "2 × Ø5.3 en X ±18, Y 32; ranura de tuerca M5", "±0.2"),
   ("Pernos de resorte inferiores", "Ø3.3 en Z 125…175 cada 5", "±0.2")]),
 ("P09", "Dedo de tope", "dedo_tope", "1", [
   ("Envolvente", "16 × 72 × 83", "±0.2"),
   ("Cara superior del tope (posición arriba)", "Z 130", "±0.1"),
   ("Barrenos M4", "3 × Ø4.3 + ranura de tuerca 7.7", "±0.2")]),
 ("P10", "Socket del perfil", "socket", "1", [
   ("Envolvente", "70 × 60 × 40", "±0.2"),
   ("Bolsa del perfil", "20.3 × 20.3 × 35", "+0.2 / 0; perpendicular a la base ≤ 0.2°"),
   ("Barrenos a la base", "4 × Ø4.6 en 56 × 48", "±0.2"),
   ("Barrenos M5 laterales", "Ø5.3, canal Ø10", "±0.2")]),
 ("P11", "Bloque de tope de profundidad", "bloque_tope", "1", [
   ("Envolvente", "22 × 20 × 12", "±0.2"),
   ("Barreno M5 + caja", "Ø5.3 / Ø10", "±0.2")]),
 ("P12", "Collarín hex (×3)", "collarin_der", "3", [
   ("Diámetro / ancho", "Ø30 / 10", "±0.2"),
   ("Barreno hex", "13.0", "±0.1"),
   ("Prisionero radial M3×8", "Ø3.3 + ranura de tuerca 5.8", "±0.2")]),
 ("P13", "Volante de 3 rayos R 60", "volante", "1", [
   ("Radio al centro de la perilla", "60", "±0.3"),
   ("Rayos", "16 × 10", "±0.2"),
   ("Barreno hex del cubo", "13.0", "±0.1"),
   ("Barreno de perilla + caja hex M5", "Ø5.3 / 8.3 entre caras × 5.5", "±0.2")]),
 ("P14", "Perilla (×3)", "perilla_1", "3", [
   ("Diámetro / largo", "Ø24 / 36, redondeo R4", "±0.2"),
   ("Barreno M5 / caja de cabeza", "Ø5.3 / Ø9.5", "±0.2")]),
 ("P16", "Abrazadera del Dremel 8250", "montaje_8250", "1", [
   ("Envolvente", "50 × 71 × 29.5", "±0.2"),
   ("Barreno del buje", "Ø34.4 (buje Ø34.0)", "+0.2 / 0; el apriete cierra la holgura"),
   ("Labio cónico superior", "45°, Ø34.4 → Ø29.0", "±0.2 (tope del buje contra el empuje)"),
   ("Ranura de apriete", "2.0 al frente, altura completa", "±0.2"),
   ("Tornillo de apriete", "M4×20 + tuerca; Ø4.3, hex 7.3 × 4.7", "±0.2"),
   ("Barrenos al deslizador", "2 × Ø5.3 en X ±18, Y 32 (iguales al montaje 05)", "posición ±0.1")]),
 ("P17", "Buje roscado 3/4\"-12 (giratorio)", "buje_roscado", "1", [
   ("Cuerpo / cuello", "Ø34.0 × 16.4 / Ø28.4 × 0.8, cono 45°", "−0.1 / −0.2"),
   ("Rosca interior", "3/4\"-12: menor Ø17.2, mayor Ø19.4 (la del montaje 05 probado)", "rosca del STL"),
   ("Largo total", "20.0", "±0.1 (sobresale 1.0 sobre P16 para que asiente el hombro del Dremel)")]),
 ("P15", "Separador hex 1.2 mm (×4)", "separador_1", "4", [
   ("Diámetro / espesor", "Ø18 / 1.2", "espesor ±0.1"),
   ("Barreno hex", "13.0", "±0.1")]),
]


def view(shape, which, tag, hidden=True):
    """devuelve (png, ancho_mm, alto_mm) de la vista; X horizontal, Y vertical tras la transformación."""
    s = shape.val()
    if which == "front":    # mira desde -Y: horizontal X, vertical Z
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)
    elif which == "right":  # mira desde +X: horizontal Y, vertical Z
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)
    bb = s.BoundingBox()
    svg = getSVG(s, {"projectionDir": (0, 0, 1), "showAxes": False, "showHidden": hidden, "width": 1400, "height": 1400,
                     "marginLeft": 20, "marginTop": 20, "strokeWidth": 0.6, "hiddenColor": (150, 150, 150)})
    f = f"{TMP}/{tag}_{which}"
    open(f + ".svg", "w").write(svg)
    subprocess.run(["rsvg-convert", "-b", "white", f + ".svg", "-o", f + ".png"], check=True)
    im = Image.open(f + ".png").convert("RGB")
    bbx = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
    im.crop(bbx).save(f + ".png")
    return f + ".png", bb.xlen, bb.ylen

def check_right():
    b = cq.Workplane().box(10, 20, 30).translate((5, 10, 15))
    s = b.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -90).rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90)
    bb = s.BoundingBox(); return round(bb.xlen), round(bb.ylen), round(bb.xmin), round(bb.ymin)
assert check_right() == (20, 30, 0, 0), check_right()

W, H = landscape(A4)
c = canvas.Canvas(OUT, pagesize=(W, H))
def dim(x0, y0, x1, y1, txt, off, horiz):
    c.setStrokeColor(colors.HexColor("#1f4e79")); c.setFillColor(colors.HexColor("#1f4e79")); c.setLineWidth(0.5)
    if horiz:
        yy = y0 - off
        c.line(x0, y0 - 2, x0, yy - 3); c.line(x1, y0 - 2, x1, yy - 3); c.line(x0, yy, x1, yy)
        for xa, s in ((x0, 1), (x1, -1)):
            p = c.beginPath(); p.moveTo(xa, yy); p.lineTo(xa + 4 * s, yy + 1.5); p.lineTo(xa + 4 * s, yy - 1.5); p.close(); c.drawPath(p, fill=1, stroke=0)
        c.setFont("Helvetica", 7.5); c.drawCentredString((x0 + x1) / 2, yy + 2, txt)
    else:
        xx = x1 + off
        c.line(x1 + 2, y0, xx + 3, y0); c.line(x1 + 2, y1, xx + 3, y1); c.line(xx, y0, xx, y1)
        for ya, s in ((y0, 1), (y1, -1)):
            p = c.beginPath(); p.moveTo(xx, ya); p.lineTo(xx - 1.5, ya + 4 * s); p.lineTo(xx + 1.5, ya + 4 * s); p.close(); c.drawPath(p, fill=1, stroke=0)
        c.saveState(); c.translate(xx + 9, (y0 + y1) / 2); c.rotate(90); c.setFont("Helvetica", 7.5); c.drawCentredString(0, 0, txt); c.restoreState()
    c.setFillColor(colors.black); c.setStrokeColor(colors.black)

for n, (code, name, key, qty, crit) in enumerate(PARTS, 1):
    shp = allp[key]
    hid = code not in ("P06", "P07", "P13", "P14")
    vs = {w: view(shp, w, code, hid) for w in ("front", "top", "right")}
    fx, fz = vs["front"][1], vs["front"][2]; ty = vs["top"][2]; ry = vs["right"][1]
    # región de dibujo: x 30..520, y 150..560 (pt)
    aw, ah = 440, 400
    sc = min(aw / (fx + ry) * 0.88, ah / (fz + ty) * 0.85, 4.0)      # pt por mm
    gap = max(30, 100 - fx * sc) / sc
    ox, oy = 45, 120
    pos = {"front": (ox, oy), "top": (ox, oy + (fz + gap) * sc), "right": (ox + (fx + gap) * sc, oy)}
    for wv, (png, a, b) in vs.items():
        x, y = pos[wv]
        c.drawImage(png, x, y, width=a * sc, height=b * sc, preserveAspectRatio=False)
    # cotas generales
    x, y = pos["front"]; dim(x, y, x + fx * sc, y, f"{fx:.1f}", 12, True)
    x, y = pos["right"]; dim(x, y, x + ry * sc, y, f"{ry:.1f}", 12, True); dim(x, y, x + ry * sc, y + fz * sc, f"{fz:.1f}", 8, False)
    x, y = pos["top"]
    dim(x, y, x + fx * sc, y + ty * sc, f"{ty:.1f}", 8, False)
    c.setFont("Helvetica-Oblique", 7); c.setFillColor(colors.grey)
    for wv, lab in (("front", "Vista frontal (desde −Y)"), ("top", "Vista superior"), ("right", "Vista lateral derecha")):
        x, y = pos[wv]; c.drawString(x, y + vs[wv][2] * sc + 3, lab)
    c.setFillColor(colors.black)
    # tabla de cotas críticas
    tx, ty0 = 545, 540
    c.setFont("Helvetica-Bold", 9); c.drawString(tx, ty0, "Cotas e interfaces críticas")
    yy = ty0 - 14; c.setFont("Helvetica-Bold", 7)
    c.drawString(tx, yy, "Elemento"); c.drawString(tx + 120, yy, "Valor"); c.drawString(tx + 200, yy, "Tolerancia")
    c.setFont("Helvetica", 6.8)
    def wrap(t, w):
        out, cur = [], ""
        for wd in t.split():
            if c.stringWidth(cur + " " + wd, "Helvetica", 6.8) > w and cur:
                out.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        return out + [cur]
    for el, val, tol in crit:
        yy -= 4
        cols = [wrap(el, 115), wrap(val, 75), wrap(tol, 75)]
        nl = max(map(len, cols))
        c.setStrokeColor(colors.HexColor("#d9d9d9")); c.line(tx, yy + 3, tx + 280, yy + 3); c.setStrokeColor(colors.black)
        for i in range(nl):
            yy -= 8.5
            for j, xo in enumerate((0, 120, 200)):
                if i < len(cols[j]): c.drawString(tx + xo, yy, cols[j][i])
    # nota general
    c.setFont("Helvetica", 6.8)
    yy -= 14
    for line in wrap(GEN, 280):
        c.drawString(tx, yy, line); yy -= 8.5
    # cuadro de títulos
    c.setLineWidth(1); c.rect(20, 20, W - 40, H - 40); c.setLineWidth(0.6)
    c.rect(20, 20, W - 40, 60)
    for xx in (330, 480, 600, 700):
        c.line(xx, 20, xx, 80)
    c.setFont("Helvetica-Bold", 10); c.drawString(30, 58, f"{code} · {name}")
    c.setFont("Helvetica", 8)
    c.drawString(30, 42, "Prensa taladro de banco para Dremel 8250 · Mecanismo V3 (CAD C2)")
    c.drawString(30, 28, "Equipo 3 · Diseño de Máquinas · Universidad Panamericana")
    c.drawString(338, 58, f"Cantidad: {qty}"); c.drawString(338, 42, "Material: PLA (V3)"); c.drawString(338, 28, "Proceso: FDM, sin soportes")
    c.drawString(488, 58, f"Escala: {sc / (72 / 25.4):.2f}:1 aprox."); c.drawString(488, 42, "Proyección: 3er ángulo"); c.drawString(488, 28, "Unidades: mm")
    c.drawString(608, 58, "Rev.: V3"); c.drawString(608, 42, "Fecha: 05/11/2026"); c.drawString(608, 28, f"Archivo: {code}_*.stl")
    c.drawString(708, 58, f"Hoja {n} de {len(PARTS)}"); c.drawString(708, 42, "Dibujó: C. Escamilla"); c.drawString(708, 28, "Revisó: I. Olivares")
    c.showPage()
c.save()
print("ok", OUT)
