"""Manual de armado detallado V3 (Dremel 8250)."""
import os, sys, glob, math
import numpy as np, trimesh
sys.path.insert(0, os.path.dirname(__file__))
from man_img import parts, render, OUTD, R
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether, CondPageBreak)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from PIL import Image as PI

OUT = "/home/claude/prensa/out/Manual_armado_V3.pdf"
DO_RENDER = "--no-render" not in sys.argv

# ------------------------------------------------------------------ cámaras
FI = [560, -600, 450]          # frente-derecha
FL = [-560, -600, 450]         # frente-izquierda
RR = [560, 620, 420]           # atrás-derecha
RL = [-560, 620, 420]          # atrás-izquierda
J = []                         # trabajos de render

def job(name, cam, tgt, fov=30, **kw):
    d = dict(name=name, cam=cam, tgt=tgt, fov=fov); d.update(kw); J.append(d); return name

# --------------------------------------------------------------- miniaturas
TH = {"P01": "cabezal_der", "P02": "cabezal_izq", "P03": "tapa_lat_der", "P04": "tapa_lat_izq", "P05": "placa_carro",
      "P06": "pinon_der", "P07": "cremallera_der", "P08": "deslizador", "P09": "dedo_tope", "P10": "socket", "P11": "bloque_tope",
      "P12": "collarin_der", "P13": "volante", "P14": "perilla_1", "P15": "separador_1", "P16": "montaje_8250", "P17": "buje_roscado"}
for code, key in TH.items():
    m = trimesh.load(f"{R}/arriba/{key}.stl"); c = m.bounds.mean(0); s = np.linalg.norm(m.bounds[1] - m.bounds[0])
    dirv = np.array([0.75, -0.9, 0.6]) if code not in ("P04", "P02") else np.array([-0.75, -0.9, 0.6])
    cam = (c + dirv / np.linalg.norm(dirv) * s * 2.3).tolist()
    job(f"th_{code}", cam, c.tolist(), 26, parts=[{"f": f"/prensa/out/_r/arriba/{key}.stl", "c": "#4d7fb0"}])

# ---------------------------------------------------------------- orientación
job("orient", FI, [0, 60, 175], parts=parts(base=True), labels=[
    ("FRENTE: aquí te paras", (0, -90, 25), (-40, 70)), ("ATRÁS: el perfil", (0, 115, 295), (-90, -50)),
    ("Cabezal", (30, 64, 262), (-30, -80)), ("Deslizador", (-54, 26, 290), (-110, -40)),
    ("DERECHA: volante", (99, 35, 230), (90, -80)), ("Dremel 8250", (0, -23, 200), (-170, 30)),
    ("Socket", (0, 75, 20), (150, 60))])
job("orient_back", RR, [0, 60, 175], parts=parts(base=True), labels=[
    ("Tapa lateral derecha", (54, 100, 250), (90, -60)), ("Perfil 2020", (0, 125, 290), (60, -60)),
    ("Resortes", (49, 37, 200), (150, 40)), ("Tope de profundidad", (21, 125, 56), (150, 30))])

# ---------------------------------------------------------------- paso 1
job("p1_insertos", [380, 520, 360], [0, 40, 190], 34,
    parts=parts(only=["cabezal", "deslizador", "cremallera_der"], t={"cabezal_der": (60, 70, 0), "cabezal_izq": (-60, 70, 0), "cremallera_der": (90, -10, -60)}),
    labels=[("Cara de atrás del deslizador:\n10 insertos (riel)", (0, 45, 200), (-200, -60)),
            ("Cara plana de cada cremallera:\n4 insertos", (118, 51, 190), (130, 40))])
job("p1_insertos_cab", [320, -520, 320], [0, 95, 200], 30,
    parts=parts(only=["cabezal"]),
    labels=[("Cara de enfrente: 4 insertos\n(placa del carro)", (-9, 63, 232), (-170, -80)),
            ("Cara lateral: 4 insertos\npor lado (tapas)", (44, 110, 250), (170, -50))])

# ---------------------------------------------------------------- paso 4
DS = ["deslizador"]
job("p4_caras", [-330, -420, 260], [0, 30, 195], 32, parts=parts(only=DS),
    labels=[("Cara de ENFRENTE\n(ve hacia ti)", (-20, 22, 260), (-160, -40)), ("Bloque de abajo\n(montaje del Dremel)", (0, 22, 100), (-150, 50)),
            ("Barrenos de acceso Ø7\n(para apretar la placa P05)", (-9, 29, 232), (190, -90)), ("Ranuras de las\ncremalleras", (-28, 29, 250), (60, -150)),
            ("Horquilla de resortes", (-48, 29, 150), (-140, 40))])
job("p4_caras_atras", RL, [0, 40, 195], 32, parts=parts(only=DS),
    labels=[("Cara de ATRÁS\n(10 insertos del riel)", (0, 45, 200), (-180, -80))])
job("p4_riel", RL, [0, 50, 195], 32, parts=parts(only=["deslizador", "REF_riel", "REF_carro", "placa_carro"], hl=["REF_riel", "REF_carro", "placa_carro"]),
    labels=[("Riel MGN9: 10 × M3×8", (0, 51.5, 120), (-190, 40)), ("Carro MGN9H\n(no lo saques del riel)", (0, 55, 215), (-220, -60)),
            ("Placa P05 (ya atornillada\nal carro en el paso 3)", (0, 63, 175), (200, 30)),
            ("8 mm libres abajo", (0, 48, 98), (130, 60))])
job("p4_crem", RL, [0, 50, 205], 32, parts=parts(only=["deslizador", "REF_riel", "cremallera"], hl=["cremallera"]),
    labels=[("Cremallera derecha\n(dientes hacia atrás)", (28, 61, 280), (190, -40)), ("Cremallera izquierda", (-28, 61, 280), (-170, -110)),
            ("Riel en medio", (0, 51.5, 160), (-150, 60))])
job("p4_crem_frente", [-150, -560, 260], [0, 30, 225], 28, parts=parts(only=["deslizador", "cremallera"], hl=["deslizador"]),
    labels=[("4 × M3×20 por cremallera,\ndesde ENFRENTE, por las ranuras", (-28, 29, 255), (-150, -110)),
            ("Tornillo al extremo de ARRIBA\nde su ranura", (28, 29, 285), (150, -70))])
job("p4_dedo", [420, 520, 250], [10, 60, 140], 30, parts=parts(only=["deslizador", "REF_riel", "cremallera", "dedo"], hl=["dedo"]),
    labels=[("Dedo de tope P09: lado DERECHO,\nabajo, apuntando hacia atrás", (22, 100, 120), (60, -130)),
            ("3 × M4×20 desde enfrente;\ntuercas en las ranuras del dedo", (22, 50, 140), (160, 70))])

# ---------------------------------------------------------------- paso 5
job("p5_buje", [-170, -300, 90], [0, -110, 25], 30,
    parts=parts(only=["montaje", "buje"], folder="exp", t={"buje": (0, 0, -60)}),
    labels=[("Abrazadera P16", (-22, -110, 30), (-150, -60)), ("Buje P17: entra POR ABAJO\n(cono hacia arriba)", (17, -110, 10), (170, 50)),
            ("Labio cónico", (0, -124, 49), (-60, -90)), ("Orejas: M4×20 + tuerca", (0, -141, 35), (170, -50))],
    arrows=[((32, -125, 0), (32, -125, 38))])
job("p5_bloque", [-300, -420, -60], [0, 20, 100], 30, parts=parts(only=["deslizador", "montaje", "buje"], hl=["montaje", "buje"]),
    labels=[("2 tuercas M5 en las ranuras\nde la cara de enfrente del bloque", (18, 22, 97), (-180, -110)),
            ("2 × M5×20 desde ABAJO\npor la ceja de P16", (-18, 32, 80), (-200, 60)),
            ("M4 de apriete: déjalo FLOJO", (0, -31, 95), (170, 60))])
job("p5_dremel", [-420, -560, 230], [0, 0, 160], 30, parts=parts(only=["deslizador", "montaje", "buje", "REF_dremel"], hl=["montaje", "buje", "REF_dremel"]),
    labels=[("Enrosca el Dremel en el buje\nhasta que asiente el hombro", (0, 0, 112), (-210, 30)),
            ("Gira Dremel + buje juntos:\nbotones e indicador AL FRENTE", (0, -23, 230), (-190, -80)),
            ("Luego aprieta el M4 (1 N·m)", (0, -31, 95), (190, 70))])

# ---------------------------------------------------------------- paso 6
job("p6_mitades", [380, -520, 300], [0, 95, 200], 30, parts=parts(only=["cabezal"], t={"cabezal_der": (45, 0, 0), "cabezal_izq": (-45, 0, 0)}),
    labels=[("P01 (derecha):\ncanales para la cabeza", (89, 63, 250), (120, -70)), ("P02 (izquierda):\n4 tuercas M3 en sus ranuras", (-89, 63, 250), (-150, -70)),
            ("4 × M3×20", (45, 63, 150), (160, 70))],
    arrows=[((80, 60, 135), (50, 60, 135)), ((-80, 60, 135), (-50, 60, 135))])
job("p6_tnuts", [260, -300, 300], [0, 115, 255], 11, parts=parts(only=["REF_perfil", "socket"]),
    labels=[("2 T-nuts M5 en la\nranura de ENFRENTE", (0, 105, 200), (-170, -40)), ("2 T-nuts M5 en cada\nranura de los LADOS", (10, 115, 210), (170, -60))])
job("p6_cabezal", FI, [0, 95, 200], 24, parts=parts(only=["REF_perfil", "socket", "cabezal"], hl=["cabezal"], t={"cabezal": (0, 0, 60)}),
    labels=[("Baja el cabezal por arriba\ndel perfil", (0, 63, 330), (-180, -40)), ("Cara de abajo del cabezal\na 130 mm de la base", (20, 63, 190), (190, 60)),
            ("6 × M5×12: 2 por los canales\nde enfrente, 4 por los lados", (30, 63, 260), (200, -70))],
    arrows=[((0, 95, 380), (0, 95, 335))])

# ---------------------------------------------------------------- paso 7 / 8 / 9
CAB = ["cabezal"]
job("p7_baleros", [480, -420, 320], [0, 85, 200], 21, parts=parts(only=CAB + ["balero_1", "balero_2"], hl=["balero_1", "balero_2"], ghost=0.25,
    t={"balero_1": (40, 0, 0), "balero_2": (-40, 0, 0)}),
    labels=[("Balero interior derecho:\nCEJA hacia la bolsa del piñón", (50, 85, 215), (170, -80)),
            ("Balero interior izquierdo", (-50, 85, 215), (-170, -70))],
    arrows=[((60, 85, 180), (20, 85, 180)), ((-60, 85, 180), (-20, 85, 180))])
job("p8_pinon", [480, -420, 320], [10, 85, 200], 22, parts=parts(only=CAB + ["balero_1", "balero_2", "separador_1", "separador_3", "pinon"],
    hl=["separador_1", "separador_3", "pinon"], ghost=0.25, t={"pinon_der": (55, 0, 0), "pinon_izq": (-55, 0, 0), "separador_1": (25, 0, 0), "separador_3": (-25, 0, 0)}),
    labels=[("1º separador P15", (40, 76, 209), (40, -150)), ("2º piñón P06", (84, 85, 230), (150, -60)),
            ("Marca de fase (punto)\nigual en los dos piñones", (84, 55, 200), (190, 70))])
job("p8_eje", [480, -420, 320], [60, 85, 200], 26, parts=parts(only=CAB + ["balero_1", "balero_2", "separador_1", "separador_3", "pinon", "eje"],
    hl=["eje"], ghost=0.25, t={"eje": (120, 0, 0)}),
    labels=[("Mete el eje hex por un lado:\npiñón > separador > 2 baleros\n> separador > piñón", (212, 85, 206), (60, -140))],
    arrows=[((250, 85, 180), (150, 85, 180))])
job("p9_tapa", [520, -420, 300], [40, 85, 200], 22, parts=parts(only=CAB + ["balero", "separador", "pinon", "eje", "tapa_lat_der"],
    hl=["tapa_lat_der", "balero_3", "separador_2"], ghost=0.25, t={"tapa_lat_der": (60, 0, 0), "balero_3": (60, 0, 0), "separador_2": (20, 0, 0)}),
    labels=[("Balero exterior a presión en la tapa:\nCEJA hacia ADENTRO (hacia el piñón)", (106, 85, 215), (110, -120)),
            ("Separador exterior P15\njunto al piñón", (62, 85, 209), (-60, -170)), ("4 × M3×16 a los insertos", (104, 60, 140), (150, 80))],
    arrows=[((115, 40, 170), (70, 40, 170))])
job("p9_collar", [520, -420, 300], [0, 85, 200], 22, parts=parts(only=CAB + ["tapa_lat", "eje", "collarin_der", "collarin_izq"], hl=["collarin_der", "collarin_izq"], ghost=0.3),
    labels=[("Collarín P12 pegado a la tapa;\nprisionero M3×8 sobre una cara plana", (59, 85, 215), (150, -90)), ("Collarín del otro lado", (-59, 85, 215), (-150, -80))])

# ---------------------------------------------------------------- paso 10
SL = ["deslizador", "REF_riel", "REF_carro", "placa_carro", "cremallera", "dedo", "montaje", "buje"]
HD = ["cabezal", "tapa_lat", "pinon", "eje", "balero", "separador", "collarin_der", "collarin_izq", "REF_perfil", "socket"]
job("p10_presentar", FI, [0, 60, 175], 30, parts=parts(only=SL + HD, hl=SL, ghost=0.3, base=True, t={p: (0, -70, 0) for p in SL}),
    labels=[("Placa P05 contra la cara\nde enfrente del cabezal", (0, -7, 230), (-200, -60)),
            ("Las cremalleras entran\nen los piñones", (28, -9, 200), (190, -40))],
    arrows=[((-60, -60, 300), (-60, 0, 300))])
job("p10_acceso", [0, -620, 200], [0, 40, 200], 21, parts=parts(only=SL + HD, hl=["deslizador", "placa_carro"], ghost=0.25),
    labels=[("Llave Allen 2.5 por los 4 barrenos Ø7\n(deslizador ARRIBA): M3×12 de P05 al cabezal", (9, 29, 232), (60, -170)),
            ("", (-9, 29, 232), (0, 0)), ("", (9, 29, 168), (0, 0)), ("", (-9, 29, 168), (0, 0))])
job("p10_sinc", [300, 600, 330], [10, 60, 200], 30, parts=parts(only=["deslizador", "cremallera", "pinon", "eje", "REF_riel"], hl=["cremallera", "pinon"], ghost=0.25),
    labels=[("Si un lado traba: afloja esa cremallera,\nrecórrela en sus ranuras (±2 mm)\ny vuelve a apretar", (28, 61, 260), (170, -100))])

# ---------------------------------------------------------------- paso 11, 12, 13
job("p11_volante", [520, -380, 260], [80, 80, 185], 30, parts=parts(only=["volante", "perilla", "collarin_ext", "eje", "tapa_lat_der", "collarin_der"],
    hl=["volante", "perilla", "collarin_ext"], ghost=0.3, t={"volante": (40, 0, 0), "perilla": (40, 0, 0), "collarin_ext": (70, 0, 0)}),
    labels=[("Perillas: M5×20, cabeza dentro de la perilla,\ntuerca M5 en la caja del rayo", (139, 33, 230), (130, -100)),
            ("Collarín exterior P12", (157, 85, 200), (160, 60))],
    arrows=[((190, 85, 175), (140, 85, 175))])
job("p12_resortes", [520, -360, 220], [40, 40, 195], 24, parts=parts(only=["tapa_lat_der", "deslizador", "REF_resortes", "cabezal_der"], hl=["REF_resortes", "tapa_lat_der", "deslizador"], ghost=0.3),
    labels=[("Perno de ARRIBA: un solo agujero (Z 210).\nM3×12 de afuera; tuerca en la cara interior", (49, 37, 210), (170, -110)),
            ("Perno de ABAJO: horquilla del deslizador\n(agujeros Z 125–175, cada 5 mm)", (49, 37, 150), (180, 60)),
            ("Perno de abajo: M3×16 + tuerca", (54, 37, 150), (190, 40))])
job("p13_tope", [480, 520, 250], [15, 110, 90], 20, parts=parts(only=["REF_perfil", "socket", "bloque_tope", "dedo", "deslizador"], hl=["bloque_tope", "dedo"], ghost=0.3, base=True),
    labels=[("Bloque P11 en la ranura lateral\nderecha del perfil: M5×16 + T-nut", (21, 125, 56), (150, 40)),
            ("El dedo baja y pega en el bloque", (22, 117, 100), (160, -70))])

FIN = job("p14_final", FI, [0, 60, 175], parts=parts(folder="abajo", base=True), labels=[("Carrera completa: 60 mm", (0, -23, 120), (-180, 40))])

if DO_RENDER:
    for k in range(0, len(J), 10):
        render(J[k:k + 10]); print("render", k + 10)

# ================================================================= PDF
ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=17, textColor=colors.HexColor("#1f3b57"), spaceAfter=4)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=12.5, textColor=colors.HexColor("#1f3b57"), spaceBefore=6, spaceAfter=3)
B = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.6, leading=12.6)
SM = ParagraphStyle("sm", parent=B, fontSize=8.3, leading=10.5, alignment=1)
TT = ParagraphStyle("tt", parent=ss["Title"], fontSize=24, textColor=colors.HexColor("#1f3b57"))
WW = letter[0] - 36 * mm

def img(name, maxw=WW, maxh=95 * mm):
    p = f"{OUTD}/{name}.png"; w, h = PI.open(p).size; s = min(maxw / w, maxh / h)
    return Image(p, w * s, h * s)
def img2(a, b, maxh=80 * mm):
    t = Table([[img(a, WW / 2 - 4, maxh), img(b, WW / 2 - 4, maxh)]], colWidths=[WW / 2, WW / 2])
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])); return t
def caja(titulo, items, bg="#eaf1f7", bd="#5b7a99"):
    rows = [[Paragraph(f"<b>{titulo}</b>", B)]] + [[Paragraph(i, B)] for i in items]
    t = Table(rows, colWidths=[WW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)), ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor(bd)),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)])); return t
def necesitas(items): return caja("Necesitas:", ["• " + i for i in items], "#f6f3e8", "#b59a3a")
def verifica(items): return caja("Verifica antes de seguir:", ["[  ]  " + i for i in items])
def ojo(t): return Paragraph(f"<font color='#b03a2e'><b>Ojo:</b> {t}</font>", B)
def sub(n, titulo, pasos, imgs=None, maxh=105 * mm):
    f = [Paragraph(f"{n}  {titulo}", H2)]
    if imgs:
        f += [img2(*imgs, maxh=maxh * 0.85) if isinstance(imgs, tuple) else img(imgs, maxh=maxh), Spacer(1, 3)]
    for i, p in enumerate(pasos, 1): f.append(Paragraph(f"<b>{i}.</b> {p}", B))
    return [KeepTogether(f), Spacer(1, 4)]
def tabla(data, cw, fs=8.5):
    st = ParagraphStyle("c", parent=B, fontSize=fs, leading=fs + 2)
    t = Table([[Paragraph(str(c), st) for c in r] for r in data], colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3b57")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9fb3c8")), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f7fa")]),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)])); return t
def pie(c, d):
    c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor("#6b7c8f"))
    c.drawString(18 * mm, 10 * mm, "Prensa para Dremel 8250 - V3 - Manual de armado detallado - Equipo 3")
    c.drawRightString(letter[0] - 18 * mm, 10 * mm, f"pág. {d.page}"); c.restoreState()

S = []
S += [Paragraph("Prensa para Dremel 8250", TT), Paragraph("Manual de armado detallado - V3 (doble piñón / cremallera, eje hex 1/2\")", H2),
      Paragraph("Diseño de Máquinas - Equipo 3", B), Spacer(1, 6), img("orient", maxh=120 * mm), Spacer(1, 4),
      Paragraph("Cómo leer este manual", H2),
      Paragraph("<b>FRENTE</b> es el lado donde está el Dremel y donde te paras. <b>ATRÁS</b> es el perfil (la columna). "
                "<b>DERECHA</b> e <b>IZQUIERDA</b> son como las ves parado al frente: el volante va a la derecha. "
                "En cada imagen, la pieza que se coloca en ese paso va <b>a color</b> y lo que ya está armado va <b>en gris transparente</b>. "
                "Las flechas rojas indican el movimiento. Cada paso termina con una lista de verificación: no sigas hasta que todo esté palomeado.", B),
      PageBreak()]
S += [Paragraph("Vista desde atrás", H1), img("orient_back", maxh=120 * mm), Spacer(1, 6),
      Paragraph("Herramientas", H2),
      Paragraph("Llaves Allen 2.5, 3 y 4 mm · cautín con punta para insertos M3 (≈ 190 °C para PLA) · prensa o tornillo de banco con tacos de madera (baleros) · "
                "segueta y lima (eje) · vernier · regla metálica · escuadra · botellas de 1 L (medir resortes) · aceite ligero.", B),
      Paragraph("Pares de apriete (en PLA, poco)", H2),
      tabla([["Tornillo", "Par", "Cómo se siente"], ["M3 en inserto", "0.5 N·m", "Firme con la llave corta, sin forzar"], ["M3 con tuerca", "0.4 N·m", "Hasta que deja de girar fácil"],
             ["M4", "1.0 N·m", "Firme con la llave en L por el lado largo"], ["M5", "1.5 N·m", "Firme, sin aplastar el plástico"]], [45 * mm, 25 * mm, WW - 70 * mm]),
      PageBreak()]
# identificación
S += [Paragraph("Identifica tus piezas impresas", H1)]
NOM = {"P01": "Cabezal derecho", "P02": "Cabezal izquierdo", "P03": "Tapa lateral der.", "P04": "Tapa lateral izq.", "P05": "Placa del carro",
       "P06": "Piñón (×2)", "P07": "Cremallera (×2)", "P08": "Deslizador", "P09": "Dedo de tope", "P10": "Socket", "P11": "Bloque de tope",
       "P12": "Collarín (×3)", "P13": "Volante", "P14": "Perilla (×3)", "P15": "Separador (×4)", "P16": "Abrazadera Dremel", "P17": "Buje roscado"}
cells, row = [], []
for code in TH:
    row.append([img(f"th_{code}", WW / 4 - 8, 34 * mm), Paragraph(f"<b>{code}</b> {NOM[code]}", SM)])
    if len(row) == 4: cells.append(row); row = []
if row: cells.append(row + [""] * (4 - len(row)))
t = Table(cells, colWidths=[WW / 4] * 4)
t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#c8d3de")),
                       ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#dfe6ee"))]))
S += [t, PageBreak()]
S += [Paragraph("Hardware", H1), tabla([["Tornillería", "Cant.", "Dónde va"],
 ["M3×8", "17", "4 carro > P05 · 10 riel > deslizador · 3 prisioneros de collarín"], ["M3×12", "6", "4 P05 > cabezal (por los barrenos Ø7) · 2 pernos superiores de resortes"],
 ["M3×16", "10", "8 tapas laterales · 2 pernos inferiores de resortes"], ["M3×20", "12", "4 unión de mitades del cabezal · 8 cremalleras"],
 ["Tuerca M3", "11", "4 unión del cabezal · 3 collarines · 4 pernos de resortes"], ["Inserto térmico M3", "30", "Cabezal 12 · deslizador 10 · cremalleras 8"],
 ["M4×20 + tuerca", "4 + 4", "3 dedo de tope · 1 apriete de la abrazadera P16"], ["M5×12", "6", "Cabezal > perfil"],
 ["M5×16", "3", "2 socket > perfil · 1 bloque de tope"], ["M5×20 + tuerca", "5 + 5", "2 abrazadera P16 > deslizador · 3 perillas"],
 ["T-nut M5", "9", "6 cabezal · 2 socket · 1 bloque de tope"], ["Eje hex 1/2\"", "185 mm", "Eje de los piñones"],
 ["Balero hex 1/2\" bridado", "4", "2 en el cabezal, 1 en cada tapa"], ["Riel MGN9 200 mm + carro MGN9H", "1", "Deslizador / placa P05"],
 ["Resortes del kit", "2", "1 por lado"]], [52 * mm, 20 * mm, WW - 72 * mm]), PageBreak()]

# ------------------------------------------------------------------ pasos
def paso(n, titulo, intro, need, subs, checks, notas=()):
    out = [Paragraph(f"Paso {n}. {titulo}", H1), Paragraph(intro, B), Spacer(1, 3), necesitas(need), Spacer(1, 4)]
    for s in subs: out += s
    for nt in notas: out.append(ojo(nt))
    out += [Spacer(1, 4), KeepTogether(verifica(checks)), PageBreak()]
    return out

S += paso(1, "Preparación", "Antes de armar, deja listas las piezas: insertos colocados, eje cortado y tuercas en los collarines.",
 ["Cautín con punta M3", "30 insertos M3", "Segueta, lima, vernier", "Eje hex 1/2\"", "3 tuercas M3"],
 [sub("1.1", "Insertos térmicos", ["Calienta el cautín a ≈ 190 °C. Pon el inserto sobre el barreno, recto, y deja que baje con el peso del cautín; no empujes de más.",
   "Detente cuando el inserto quede a ras de la cara. Retira el cautín recto y espera 1 minuto antes de atornillar.",
   "<b>Cabezal:</b> 4 en la cara de enfrente y 4 en cada cara lateral (12). <b>Deslizador:</b> 10 en la cara de atrás. <b>Cremalleras:</b> 4 en la cara plana de cada una (8)."],
   ("p1_insertos_cab", "p1_insertos")),
  sub("1.2", "Eje", ["Marca 185 mm en el eje hex, córtalo con segueta y lima las dos puntas hasta quitar la rebaba.",
   "Prueba que el eje entre deslizando en P06, P12, P13 y P15. Si alguno aprieta, lija el barreno; no lo metas a golpes."]),
  sub("1.3", "Collarines", ["Mete una tuerca M3 en la ranura de cada collarín P12 y pon el prisionero M3×8 sin que asome por dentro."])],
 ["Insertos a ras y sin plástico en la rosca (prueba con un tornillo).", "Eje de 185 ± 1 mm, sin rebaba.", "El eje entra a mano en todas las piezas hex."])

S += paso(2, "Socket P10 y perfil en la base", "El socket nuevo sujeta el perfil 10 mm más atrás que el original.",
 ["Socket P10", "Perfil 2020", "2 T-nuts M5", "2 M5×16", "Tornillos originales de la base"],
 [sub("2.1", "Socket a la base", ["Quita el socket viejo con el perfil.", "Atornilla P10 a la base con los tornillos originales (mismos barrenos)."]),
  sub("2.2", "Perfil", ["Mete 2 T-nuts M5 en las ranuras laterales del perfil, a la altura de los canales del socket.",
   "Entra el perfil en P10 hasta el fondo y aprieta los 2 M5×16 por los canales Ø10 de los lados."], "p6_tnuts", maxh=75 * mm)],
 ["Perfil a escuadra con la base en las dos direcciones.", "El perfil no se mueve al empujarlo."])

S += paso(3, "Carro MGN9H en la placa P05", "La placa P05 es la que después une el carro con el cabezal.",
 ["Riel MGN9 con su carro MGN9H", "Placa P05", "4 M3×8"],
 [sub("3.1", "Atornillar", ["Deja el carro en su riel (no lo saques: se caen las bolas).",
   "Apoya P05 sobre el carro, con las cajas de las cabezas hacia afuera, y atornilla 4 M3×8."])],
 ["Cabezas al ras o abajo de la cara de P05.", "El carro corre suave por todo el riel."], ["Si tu carro tiene barrenos ciegos de 3 mm, no uses tornillos más largos que M3×8."])

S += paso(4, "Deslizador P08: riel, cremalleras y dedo",
 "Aquí armas todo lo que sube y baja con el Dremel. Trabaja con el deslizador acostado sobre la mesa. Primero identifica sus caras:",
 ["Deslizador P08 (con 10 insertos)", "Riel + carro + P05 (paso 3)", "2 cremalleras P07 (con insertos)", "Dedo P09",
  "10 M3×8, 8 M3×20, 3 M4×20 + 3 tuercas M4", "Llaves Allen 2.5 y 3"],
 [sub("4.1", "Reconoce las caras del deslizador", ["La <b>cara de enfrente</b> tiene las cajas de las cabezas de los tornillos, las ranuras de las cremalleras y los 4 barrenos de acceso Ø7.",
   "La <b>cara de atrás</b> es plana y tiene la fila de 10 insertos del riel. El <b>bloque grueso</b> va <b>abajo</b>: ahí se atornilla el Dremel.",
   "Las <b>horquillas</b> de los lados, abajo, son para los resortes."], ("p4_caras", "p4_caras_atras")),
  sub("4.2", "Riel MGN9", ["Acuesta el deslizador con la <b>cara de atrás hacia arriba</b>.",
   "Pon el riel sobre la fila de insertos, centrado de lado a lado. Deja 8 mm libres abajo (lado del bloque) y 2 mm arriba.",
   "El carro con la placa P05 va montado en el riel; P05 queda <b>hacia arriba</b>, lejos del deslizador.",
   "Atornilla los 10 M3×8 por los barrenos del riel. Recorre el carro hacia arriba y abajo para descubrir cada tornillo. Aprieta del centro hacia las puntas."],
   "p4_riel"),
  sub("4.3", "Cremalleras", ["Coloca cada cremallera con su <b>cara plana contra la cara de atrás</b> del deslizador y los <b>dientes hacia arriba</b> (hacia afuera), una a cada lado del riel.",
   "Voltea el deslizador. Desde la <b>cara de enfrente</b>, pasa 4 M3×20 por las ranuras de cada lado hasta los insertos de la cremallera.",
   "Deja cada tornillo en el <b>extremo de arriba de su ranura</b>, para que las dos cremalleras queden a la misma altura. Apriétalos suave (después se sincronizan en el paso 10)."],
   ("p4_crem", "p4_crem_frente")),
  sub("4.4", "Dedo de tope P09", ["El dedo va del <b>lado derecho</b>, en la parte de <b>abajo</b> de la cara de atrás, y su brazo <b>apunta hacia atrás</b> (hacia el perfil).",
   "Mete 3 tuercas M4 en las ranuras del dedo. Desde la cara de enfrente, pasa 3 M4×20 por las cajas y apriétalos (1 N·m)."], "p4_dedo")],
 ["Riel recto: regla metálica encima, sin luz.", "El carro corre de punta a punta sin trabarse.", "Las dos cremalleras a la misma altura (regla a través de los dientes).",
  "Dedo firme, del lado derecho, apuntando hacia atrás."])

S += paso(5, "Abrazadera y Dremel 8250", "La abrazadera P16 se atornilla abajo del deslizador. El buje P17 gira dentro de ella para que el Dremel quede con los botones al frente.",
 ["Abrazadera P16, buje P17", "1 M4×20 + tuerca M4", "2 M5×20 + 2 tuercas M5", "Dremel 8250", "Llaves Allen 3 y 4"],
 [sub("5.1", "Buje en la abrazadera", ["Mete el buje P17 en P16 <b>por abajo</b> (con el cono del buje hacia arriba) hasta que asiente en el labio.",
   "Pon la tuerca M4 en la caja de una oreja y el M4×20 por la otra. Déjalo <b>flojo</b>: el buje debe girar con la mano."], "p5_buje", maxh=80 * mm),
  sub("5.2", "Abrazadera al deslizador", ["Mete 2 tuercas M5 en las ranuras de la <b>cara de enfrente del bloque</b> de abajo del deslizador.",
   "Pon P16 debajo del bloque, con la <b>ceja hacia atrás</b> y las orejas al frente.", "Atornilla 2 M5×20 <b>desde abajo</b> por la ceja hasta las tuercas (1.5 N·m)."], "p5_bloque"),
  sub("5.3", "Dremel orientado", ["Quita el capuchón de la nariz del Dremel. Enrosca el Dremel en el buje hasta que el hombro asiente, firme a mano.",
   "Gira el Dremel <b>junto con el buje</b> hasta que los botones y el indicador de batería queden <b>al frente</b>.",
   "Aprieta el M4×20 (1 N·m). Para cambiar de orientación o quitar el Dremel, solo afloja este tornillo."], "p5_dremel")],
 ["La abrazadera asienta contra el bloque, sin luz.", "Con el M4 apretado, el Dremel no gira con la mano.", "Botones e indicador al frente.",
  "Al empujar la boquilla hacia arriba, el Dremel no sube."], ["Retira el Dremel antes de los pasos 6 a 10 si te estorba: solo afloja el M4 y desenróscalo."])

S += paso(6, "Cabezal en el perfil", "El cabezal sostiene el eje de los piñones y el carro. Se arma en dos mitades.",
 ["Cabezal P01 y P02", "4 M3×20 + 4 tuercas M3", "6 T-nuts M5", "6 M5×12", "Llaves Allen 2.5 y 4"],
 [sub("6.1", "Juntar las mitades", ["Mete 4 tuercas M3 en las ranuras de P02 (izquierda).", "Junta P01 y P02 por sus caras planas y atornilla 4 M3×20 desde los canales de P01. Apriete medio: se aprietan del todo en el paso 9."], "p6_mitades"),
  sub("6.2", "T-nuts en el perfil", ["Desliza 2 T-nuts M5 en la ranura de enfrente del perfil y 2 en cada ranura lateral (6 en total), por la punta de arriba."], "p6_tnuts", maxh=70 * mm),
  sub("6.3", "Bajar y fijar el cabezal", ["Baja el cabezal por la punta de arriba del perfil (el perfil entra en la bolsa trasera del cabezal).",
   "Pon la cara de abajo del cabezal a <b>130 mm</b> de la base (mide con el vernier o un taco).",
   "Alinea las T-nuts con los canales y aprieta los 6 M5×12: 2 por los canales de enfrente y 4 por los lados."], "p6_cabezal")],
 ["Cabezal a escuadra con el perfil.", "Sin escalón entre las dos mitades.", "Bolsas de los piñones limpias."], ["Si usas brocas largas, sube el cabezal en el perfil."])

S += paso(7, "Baleros interiores", "Cada mitad del cabezal lleva un balero dentro de la bolsa del piñón.",
 ["2 baleros hex bridados", "Prensa con tacos de madera"],
 [sub("7.1", "Presionar", ["Entra el balero por la bolsa del piñón (lado abierto del cabezal), con la <b>ceja hacia afuera</b>, es decir, hacia la bolsa.",
   "Presiona con la prensa sobre el anillo exterior hasta que la ceja asiente. Repite del otro lado."], "p7_baleros")],
 ["Ceja asentada en todo su contorno.", "El anillo interior gira libre.", "El hex de los dos baleros está alineado (prueba pasando el eje)."])

S += paso(8, "Piñones y eje", "Los piñones van dentro de las bolsas, con un separador entre cada piñón y su balero.",
 ["2 piñones P06", "2 separadores P15", "Eje hex 185 mm"],
 [sub("8.1", "Separador y piñón en cada bolsa", ["En cada bolsa, pon primero un separador P15 contra el balero interior.", "Después mete el piñón con su <b>marca de fase</b> visible."], "p8_pinon"),
  sub("8.2", "Eje", ["Mete el eje desde un lado y pásalo por: piñón, separador, los 2 baleros, separador y piñón del otro lado.",
   "Deja el eje centrado: sobresale lo mismo de cada lado.", "Gira los piñones sobre el hex hasta que las dos marcas de fase queden en la misma posición."], "p8_eje")],
 ["Marcas de fase alineadas vistas de frente.", "El eje gira sin puntos duros."])

S += paso(9, "Tapas laterales y collarines", "Las tapas llevan el balero exterior y cierran las bolsas de los piñones.",
 ["Tapas P03 y P04", "2 baleros hex bridados", "2 separadores P15", "8 M3×16", "2 collarines P12"],
 [sub("9.1", "Balero en cada tapa", ["Presiona un balero en la tapa con la <b>ceja hacia adentro</b> (hacia el piñón)."]),
  sub("9.2", "Separador y tapa", ["Pon un separador P15 en el eje, pegado al piñón.", "Entra la tapa sobre el eje y atornilla 4 M3×16 a los insertos de la cara lateral.",
   "Aprieta ahora los 4 M3×20 de la unión de las mitades del cabezal, con el eje puesto (así quedan alineados los baleros)."], "p9_tapa"),
  sub("9.3", "Collarines", ["Pon un collarín P12 en cada punta, pegado a la tapa, dejando el grosor de una hoja de papel (≈ 0.3 mm).",
   "Aprieta su prisionero sobre una cara plana del hex."], "p9_collar")],
 ["El eje gira suave con una mano.", "No tiene juego de arriba abajo.", "Juego a lo largo del eje ≤ 0.5 mm."])

S += paso(10, "Unir el deslizador al cabezal", "Ahora el deslizador (con riel, carro y P05) se atornilla al cabezal. Es el paso más delicado.",
 ["Deslizador armado (pasos 4 y 5)", "4 M3×12", "Llave Allen 2.5 larga"],
 [sub("10.1", "Presentar", ["Gira el eje para que en cada piñón quede un hueco entre dientes mirando al frente.",
   "Sube el deslizador hasta su posición más alta en el riel.",
   "Acerca el deslizador al cabezal: la placa P05 se apoya en la cara de enfrente del cabezal y las cremalleras entran en los piñones."], "p10_presentar"),
  sub("10.2", "Atornillar P05 por los barrenos de acceso", ["Mira la cara de enfrente del deslizador: por los 4 barrenos Ø7 se ven los barrenos de P05.",
   "Mete cada M3×12 con la llave por el barreno Ø7 y atorníllalo a los insertos del cabezal. Si no ves un barreno, mueve el deslizador un poco hasta que coincida."], "p10_acceso"),
  sub("10.3", "Sincronizar las cremalleras", ["Gira el eje y recorre toda la carrera.", "Si un lado traba o hace ruido, afloja los 4 tornillos de esa cremallera, gira el eje un poco para que se acomode en su ranura y vuelve a apretar.",
   "Al final aprieta los 8 tornillos de las cremalleras (0.5 N·m) y marca su posición con plumón."], "p10_sinc")],
 ["Los 4 M3×12 apretados.", "Carrera completa de 60 mm sin puntos duros.", "Arriba, el dedo toca el cabezal; abajo, toca el socket.", "Se ve un poco de juego entre dientes en los dos piñones."])

S += paso(11, "Volante", "El volante puede ir a la derecha (dibujo) o a la izquierda.",
 ["Volante P13", "3 perillas P14", "3 M5×20 + 3 tuercas M5", "Collarín exterior P12"],
 [sub("11.1", "Perillas y volante", ["Mete la tuerca M5 en la caja de cada rayo. Atornilla cada perilla con un M5×20, cabeza dentro de la perilla.",
   "Entra el volante en la punta del eje, por fuera del collarín, y fija el collarín exterior con su prisionero."], "p11_volante")],
 ["Perillas firmes.", "El volante no tiene juego.", "Al girar, nada toca."], ["Para cambiarlo de lado: quita el collarín exterior y el volante y pásalos a la otra punta."])

S += paso(12, "Resortes", "Los resortes regresan el deslizador arriba. Primero mide su constante k para elegir los agujeros.",
 ["2 resortes del kit", "2 M3×12 + 2 M3×16 + 4 tuercas M3", "Vernier, 2 botellas de 1 L"],
 [sub("12.1", "Medir k", ["Cuelga el resorte y mide su largo libre L0. Cuelga 1 L de agua y mide L1; cuelga 2 L y mide L2.",
   "k = 9.8 / (L2 − L1) en N/mm. Anota el valor en el reporte."]),
  sub("12.2", "Horquilla de la tapa", ["La horquilla superior es maciza y tiene un solo agujero (Z 210). La tuerca M3 va en la caja hexagonal de la cara interior; el M3×12 entra por el realce de la cara exterior."], "tapa_horquilla_int", maxh=70 * mm),
  sub("12.3", "Colgar", ["Arriba: mete una tuerca M3 en la caja hexagonal de la cara INTERIOR de la horquilla de la tapa (la cara que ve al deslizador). Pasa un M3×12 desde el realce de la cara exterior, a través de toda la horquilla, y apriétalo a la tuerca. Engancha el resorte en el perno como lo definió el equipo. Hazlo antes de montar el deslizador (paso 10), porque después la tuerca queda tapada.",
   "Abajo: pon un perno M3×16 + tuerca en la horquilla del deslizador, del mismo lado.",
   "Cuelga 1 resorte entre los dos pernos. Elige el agujero de abajo (Z 125–175) para que, con el deslizador arriba, el resorte ya esté estirado 5–10 mm.", "Repite del otro lado con los mismos agujeros."], "p12_resortes")],
 ["El deslizador sube solo desde cualquier punto.", "Abajo, la perilla se mueve sin esfuerzo excesivo (≤ 25 N).", "Ningún resorte se estira más del doble de su largo."])

S += paso(13, "Tope de profundidad", "El bloque P11 en el perfil detiene al dedo y fija la profundidad.",
 ["Bloque P11", "1 M5×16 + 1 T-nut M5"],
 [sub("13.1", "Colocar", ["Mete una T-nut en la ranura lateral derecha del perfil, debajo del dedo.", "Presenta el bloque, baja el Dremel con la broca hasta la profundidad que quieres, sube el bloque hasta tocar el dedo y aprieta el M5×16."], "p13_tope")],
 ["La broca se detiene donde marcaste.", "El bloque no se recorre al golpearlo."])

S += paso(14, "Prueba final", "Antes de taladrar, haz las pruebas en este orden.",
 ["Escuadra", "MDF o madera de prueba", "Lentes de seguridad"],
 [sub("14.1", "Pruebas", ["20 ciclos completos sin Dremel encendido.", "Escuadra contra la broca a 0° y 90°: debe quedar perpendicular a la mesa.",
   "Enciende el Dremel a 15 000 rpm y barrena MDF con broca de 2 mm.", "Lubrica el riel con aceite ligero. Reaprieta todo después de 2 h de uso."], FIN)],
 ["Broca perpendicular.", "Sin ruidos ni saltos de diente.", "Regresa arriba en todos los ciclos."])
S.pop()
doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm, bottomMargin=16 * mm,
                        title="Manual de armado detallado - Prensa Dremel 8250 V3", author="Equipo 3")
doc.build(S, onFirstPage=pie, onLaterPages=pie)
print("ok", OUT)
