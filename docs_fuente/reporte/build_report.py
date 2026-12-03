import copy, re, json
import docx
from docx.shared import Inches, Pt
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

SRC = "draft.docx"
OUT = "/home/claude/prensa/out/Equipo_03_Avance_03_Taladro_de_banco.docx"
R = "/home/claude/prensa/rep/crop/"
MED = "drf/word/media/"
d = docx.Document(SRC)
body = d.element.body
for el in list(body):
    if el.tag != qn("w:sectPr"):
        body.remove(el)
TW = 10080  # ancho útil (dxa)

def _runs(p, text, italic=False, size=None, bold=False):
    # **negritas** simples
    parts = re.split(r"(\*\*[^*]+\*\*)", text)
    for s in parts:
        if not s:
            continue
        b = s.startswith("**")
        r = p.add_run(s[2:-2] if b else s)
        r.bold = b or bold
        r.italic = italic
        if size:
            r.font.size = Pt(size)

def T_(t): d.add_paragraph(t, style="Title")
def H1(t): d.add_paragraph(t, style="Heading 1")
def H2(t): d.add_paragraph(t, style="Heading 2")
def P(t, italic=False, size=None):
    p = d.add_paragraph(style="Normal"); _runs(p, t, italic, size); return p
def CAP(t):
    p = P(t, italic=True, size=9); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
def IMG(path, w):
    p = d.add_paragraph(style="Normal"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(w)); p.paragraph_format.keep_with_next = True
def IMG2(a, b, h, ca, cb):
    t = d.add_table(rows=2, cols=2)
    for i, (f, c) in enumerate(((a, ca), (b, cb))):
        p = t.cell(0, i).paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(f, height=Inches(h))
        q = t.cell(1, i).paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _runs(q, c, italic=True, size=9)
    P("")

def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def _cell(text, w, head):
    shd = '<w:shd w:val="clear" w:color="auto" w:fill="E8EEF4"/>' if head else ""
    bd = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="D9D9D9"/>' for s in ("top", "left", "bottom", "right"))
    paras = ""
    for line in str(text).split("\n"):
        segs = re.split(r"(\*\*[^*]+\*\*)", line)
        runs = ""
        for s in segs:
            if not s:
                continue
            b = head or s.startswith("**")
            s2 = s[2:-2] if s.startswith("**") else s
            runs += f'<w:r><w:rPr>{"<w:b/>" if b else ""}<w:sz w:val="17"/></w:rPr><w:t xml:space="preserve">{_esc(s2)}</w:t></w:r>'
        paras += f'<w:p><w:pPr><w:spacing w:before="50" w:after="50"/></w:pPr>{runs}</w:p>'
    return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:tcBorders>{bd}</w:tcBorders>{shd}<w:vAlign w:val="center"/></w:tcPr>{paras}</w:tc>'
def TBL(headers, rows, fr):
    tot = sum(fr); ws = [int(TW * f / tot) for f in fr]; ws[-1] = TW - sum(ws[:-1])
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in ws)
    x = f'<w:tbl {nsdecls("w")}><w:tblPr><w:tblW w:w="{TW}" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>'
    x += '<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' + "".join(_cell(h, w, True) for h, w in zip(headers, ws)) + "</w:tr>"
    for r in rows:
        x += '<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(_cell(c, w, False) for c, w in zip(r, ws)) + "</w:tr>"
    x += "</w:tbl>"
    body.insert(len(body) - 1, parse_xml(x))
    P("")
def BR():
    p = d.add_paragraph(); p.add_run().add_break(docx.enum.text.WD_BREAK.PAGE)

for p in d.sections[0].footer.paragraphs:
    for r in p.runs:
        if "______" in r.text: r.text = r.text.replace("______", "3")
# ===================================================================
T_("Reporte de avance del taladro de banco")
P("Formato editable para documentar el diseño, la fabricación y el ensamble del proyecto. Complete los campos con resultados verificables y vincule las decisiones con la evidencia presentada.")

H1("1 Datos generales")
H2("Institución y grupo"); P("Universidad Panamericana · Grupo 1326 (ML26 Otoño) · Asignatura: Diseño de Máquinas")
H2("Profesor"); P("José Antonio Souza Jiménez")
H2("Número de equipo y nombre del proyecto"); P("Equipo 3 · Prensa taladro de banco para rotomultiherramienta Dremel 8250 (mecanismo de doble piñón–cremallera)")
H2("Número de avance y fecha de entrega"); P("Avance No. 3 · Fecha de entrega: 05/11/2026")
H2("Periodo reportado y versión del diseño")
P("Periodo: 13/10/2026 – 05/11/2026 · Versión del diseño: **V3 «doble piñón–cremallera con eje hexagonal de 1/2\"»** (modelo CAD C2), impresa toda en PLA. Es el diseño de detalle del mecanismo propuesto en el avance 2; los cambios respecto a esa propuesta se justifican en la sección 3. La V4 será la versión industrial en metal: base de hierro fundido, cabezal de aluminio fundido, engranes de acero tallados y deslizador maquinado en CNC.")
TBL(["Integrante", "Matrícula", "Responsabilidad y contribución en este avance"], [
    ["Ian Carlo Olivares Chávez", "0267685", "Verificación y pruebas: registro de fallas del prototipo V2 (E01, E02); en V3, revisión dimensional de las piezas impresas con vernier, aplicación de la lista de verificación del manual en cada paso del ensamble, plan de pruebas y control de seguridad."],
    ["Carlos Emiliano Escamilla Garibay", "0267401", "CAD paramétrico C2 (CadQuery), revisión de interferencias en 3 posiciones, cálculos (Lewis, eje, baleros, riel, resortes, topes), STEP/STL (E03–E08). Impresión de piezas de la V3 en PLA."],
    ["Manuel Harari López", "0223147", "Fichas DFM/DFA e inyección, BOM con tornillería verificada, manual de armado, análisis de riesgos (E09, E10). Impresión de piezas de la V3 en PLA."],
], [2.2, 1.3, 5.5])

H1("2 Resumen del avance")
P("En esta etapa se cerró el diseño de detalle del mecanismo de piñón–cremallera definido en el avance anterior. El modelo paramétrico C2 define todas las piezas, uniones, holguras FDM, anclajes de resortes y topes. La transmisión usa dos piñones iguales (m = 3, z = 18, b = 25 mm) sobre un eje hexagonal de 1/2\" que gira en 4 baleros hex bridados. Los piñones engranan con dos cremalleras simétricas atornilladas al deslizador, a los lados del riel MGN9H. Un volante de 3 rayos (R = 60 mm) se monta a la izquierda o a la derecha. Todas las piezas se imprimen en PLA. El cabezal, partido en dos mitades para imprimirse sin soportes, encierra los piñones y sirve de resguardo. La carrera es de 60 mm, con tope superior, tope de profundidad ajustable de 0 a 48 mm y tope duro inferior. Con 150 N en la perilla, el diente queda en 14.4 MPa (≤ 15 MPa) aunque un solo piñón cargue todo, y el eje tiene n ≈ 7. La revisión de interferencias por intersección de sólidos, en un barrido de 7 posiciones (0 a 60 mm cada 10 mm), no encontró choques fuera del contacto intencional del dedo con el tope. Se entregan STEP, 17 STL, 15 planos 2D con cotas y tolerancias críticas, BOM y un manual de armado de 17 páginas con 14 pasos. La V3 física se imprime y arma para la entrega del 05/11; sus fotos y mediciones se registran en la sección 7 (E12). Pendientes críticos: medir la constante k de los resortes y completar las pruebas funcionales.")
H2("Objetivo de esta entrega")
P("1) Cerrar el CAD de detalle con cada barreno, tornillo, inserto, tuerca, anclaje y tope definido. 2) Verificar las interferencias en toda la carrera. 3) Sustentar con cálculos el engrane, el eje, los baleros, el riel, los topes y los resortes. 4) Entregar STL, planos 2D, BOM y manual de armado, de modo que el prototipo funcione a la primera. 5) Imprimir y armar la V3 en PLA con eje y baleros hex.")

H1("3 Diseño funcional y cálculos")
P("Supuestos: 150 N en la perilla como caso extremo (fuerza máxima de una mano sobre una perilla); σ_adm = 15 MPa para PLA impreso en carga repetida (justificación en el Anexo A5); Kv ≈ 1 (velocidad de paso < 0.1 m/s). Unidades SI (mm, N, MPa). El desarrollo completo está en los Anexos A1–A4 y en Memoria_calculo_V3_V4.pdf.")
TBL(["Parámetro o análisis", "Requisito o dato", "Resultado y decisión", "Evidencia"], [
    ["Velocidad y transmisión", "Dremel 8250: 12 V, sin escobillas, 5 000–30 000 rpm, 590 g, 244 × 54 × 47 mm; la potencia no se publica y se toma 130 W como cota superior. Carrera ≥ 50 mm. Giro del volante < 180°.",
     "Piñón m = 3, z = 18 → d = 54 mm. Avance por vuelta π·d = 169.6 mm; la carrera de 60 mm requiere **127°** de volante. Ventaja mecánica R/r = 60/27 = **2.22**. Velocidad recomendada para brocas de 1–3 mm en madera o plástico: 10 000–20 000 rpm.", "Anexo A1"],
    ["Potencia y torque", "T husillo = P/ω a 15 000 rpm. Caso extremo: 150 N en la perilla.",
     "T husillo ≈ 0.083 N·m (cota superior). Par en el eje T = 150 × 0.060 = **9.0 N·m** → Wt = T/r = 333 N. Uso normal: 30 N de empuje en la broca requieren 13.5 N en la mano.", "Anexo A1"],
    ["Cargas y resistencia", "Lewis σ = Wt/(b·m·Y), con Y(18) = 0.309. Eje hex de 1/2\": se diseña con Al 6061-T6 (Sy = 276 MPa), el material más débil que puede entregar robótica. Baleros: C₀ = 2 220 N. DCL del eje en la Figura A.",
     "Piñón: σ = **14.4 MPa** ≤ 15 MPa suponiendo que **un solo piñón toma toda la carga** (peor caso por desalineación), así que el reparto entre los dos no es necesario para la seguridad. Cremallera: σ = 9.2 MPa. Eje (flexión + torsión en el balero B3, Von Mises): σ′ = 55 MPa → n ≈ **5.0**; si es 7075-T6 o acero, n ≥ 9. Balero más cargado (B3): 548 N → n₀ ≈ **4.1**. Dedo de tope: 7.8 MPa. Rayos del volante: 14.1 MPa (n ≈ 3.5).", "Anexo A2; Figura A"],
    ["Rigidez y estabilidad", "Columna 2020 (I ≈ 7 000 mm⁴, W ≈ 700 mm³) con brazo de 115 mm. Riel MGN9H: momento estático de cabeceo M₀Y = 18.6 N·m (catálogo HIWIN MGN 2023).",
     "Columna (flexión alrededor del eje X, L efectiva 170 mm desde el socket): con 50 N, σ = 8.2 MPa y giro de 0.12°; con 300 N, σ = 49 MPa (n ≈ 3). Riel: 2–3 N·m en uso normal (n₀ ≈ 6–9); en el abuso de 300 N, 16.5 N·m (n₀ = 1.13). El límite físico es la fuerza de la mano: 150 N en la perilla dan como máximo 333 N en la broca. La base se fija al banco con 2 prensas C.", "Anexo A3"],
    ["Resortes de retorno", "Peso móvil ≈ 972 g = 9.5 N, más ≈ 1 N de fricción del riel. Objetivo: ≥ 12 N arriba entre los dos lados.",
     "Anclajes: arriba un solo perno M3×12 por lado en la horquilla maciza de la tapa (Z 210), con tuerca M3 en la cara interior; abajo M3×16 en el deslizador (Z 125–175, cada 5 mm). La distancia entre pernos en la posición de arriba (L_home) es ajustable de 35 a 135 mm. Van 1 resorte o 2 en serie por lado. La k se mide con 1 L y 2 L de agua y con ella se eligen los agujeros.", "Anexo A4"],
    ["Juego entre dientes e interferencias", "j ≥ 0.2 mm. Barrido de 7 posiciones en la carrera.",
     "Se aumenta la distancia entre centros Δa = j/(2·tan 20°) = 0.34 mm, con lo que j ≈ 0.25 mm. En el CAD hay 0.118 mm de holgura normal por flanco en toda la carrera. Interferencias: **ninguna** en 0, 10, 20, 30, 40, 50 y 60 mm, con piñones, eje y volante girados según el avance; el único contacto es el del dedo con el bloque de tope (a 38 mm con el bloque de ejemplo), que es su función.", "E06, E14"],
], [1.5, 2.2, 4.3, 1.2])
IMG(R + "dcl_eje.png", 6.8)
CAP("Figura A. Diagrama de cuerpo libre del eje (vista superior, X a la derecha) en el caso extremo: 150 N en la perilla y un solo piñón cargado. El torque del husillo (0.083 N·m) es una reacción sobre el montaje del Dremel y no pasa por el eje del piñón.")

H2("Cambios del diseño respecto a la entrega anterior y su justificación")
P("La arquitectura se mantiene (piñón–cremallera accionado por volante de 3 rayos). Los cambios surgen del diseño de detalle y de los recursos reales disponibles:")
TBL(["Aspecto", "Avance 2 (propuesta)", "V3 (este avance, CAD C2)", "Justificación"], [
    ["Engrane", "1 piñón m 2, z 20, b 15; 1 cremallera de 90 mm", "2 piñones m 3, z 18, b 25; 2 cremalleras de 11 dientes", "Con el caso extremo de 150 N en la perilla, m 2 b 15 daba σ > 15 MPa. Las dos cremalleras simétricas evitan el momento lateral sobre el riel. Con z = 18, cada cara del hex equivale a 3 dientes, así que los piñones quedan en fase sin ajuste."],
    ["Eje y apoyos", "Varilla de acero Ø8 h6 con plano en D sobre 2 rodamientos 608ZZ", "Eje hexagonal FRC de 1/2\" × 185 mm sobre 4 baleros hex bridados", "La varilla no se consiguió a tiempo y un eje impreso de Ø8 llega a 90 MPa. El hex lo presta el equipo de robótica y transmite el par por caras planas, sin opresor ni limado."],
    ["Material", "PETG en piñón, cremallera, caja y volante; PLA en el resto", "Todo en PLA (V3). En V4 industrial: hierro fundido, aluminio fundido y maquinado, acero tallado y zamak", "El PLA es el material disponible, el más rígido y exacto de imprimir, y cumple Lewis en el caso extremo (14.4 ≤ 15 MPa). La V3 valida geometría, ensamble y funcionamiento; la V4 lleva el diseño a metal para producción en serie."],
    ["Guía lineal", "MGN12H (conservada)", "MGN9H, riel de 200 mm", "Es el riel que compró el equipo; se verificaron sus cargas (Anexo A3)."],
    ["Soporte y caja", "Soporte V2 recortado + caja del piñón atornillada", "Cabezal partido (P01/P02) + tapas (P03/P04) + placa del carro (P05)", "El cabezal integra la caja y el resguardo. Las mitades se imprimen sin soportes y se evita el recorte manual de piezas V2, que eran débiles."],
    ["Deslizador y socket", "Deslizador V2 con insertos añadidos", "Deslizador nuevo P08 y socket P10 (perfil 10 mm más atrás)", "Dan espacio a las dos cremalleras, las horquillas de resortes, los barrenos de acceso Ø7 para la llave y la holgura con el Dremel (Ø50)."],
    ["Volante y carrera", "R = 70 mm, carrera de 50 mm", "R = 60 mm, carrera de 60 mm", "Así el volante cabe en la cama con margen y se gira 127° para toda la carrera. La carrera mayor admite brocas más largas."],
    ["Insertos", "Barrenados a mano con plantilla", "Barrenos Ø4.1 impresos (30 insertos)", "No se perfora nada: menos error de posición y menos tiempo de taller."],
    ["Montaje del Dremel", "Montaje 05 con rosca fija 3/4\"-12 (Dremel 3300)", "Abrazadera partida P16 + buje roscado giratorio P17 (Dremel 8250)", "Con rosca fija, el Dremel queda en el ángulo en que asienta el hombro; con el 8250 los botones quedaban hacia un lado. El buje gira dentro de la abrazadera hasta que los botones quedan al frente y un M4 lo fija. La rosca del buje es la del montaje 05, que ya funcionó."],
    ["Topes", "Sin definir", "Arriba: dedo contra el cabezal. Profundidad: bloque P11 en el perfil (0–48 mm). Abajo: dedo contra el socket (60 mm).", "Requisito de seguridad y de repetibilidad de profundidad."],
], [1.2, 2.0, 2.2, 3.6])
P("Equivalencia de códigos: TB-06 → P07; TB-07 → P06; TB-08 → P01–P04; TB-09 → C01; TB-10 → P13/P14; TB-03 → P01/P02/P05; TB-05 → P08. Toda la tornillería sigue siendo M3/M4/M5 de máximo 20 mm.")

# ===================================================================
H1("4 Ficha de diseño de cada componente")
P("Todas las piezas de la V3 se imprimen en PLA (insertos térmicos colocados a ≈ 190 °C). Holguras FDM comunes, ya incluidas en los STL: barreno para tornillo +0.3 mm, cajas de cabeza o tuerca +0.5 mm, inserto M3 Ø4.1 × 8–10 mm de profundidad, alojamiento de balero Ø28.53 (OD −0.05, a presión) y barreno hex de 13.0 mm entre caras. Ninguna pieza requiere soportes y todas caben en una cama de 220 × 220 mm. Los planos de cada pieza, con cotas e interfaces críticas, están en Planos_V3_C2.pdf (E13).")
P("Costo y desperdicio: ≈ 0.91 kg de PLA más 10 % de margen por fallas y bordes ≈ 1.0 kg (≈ $350 MXN a $350/kg). Sin soportes ni balsa, el desperdicio es solo la purga y el borde. La tornillería, los insertos y las T-nuts salen del inventario ($0) y el eje y los baleros los presta robótica ($0). Herramientas: llaves Allen 2.5/3/4, cautín para insertos, prensa de banco, segueta y lima, vernier.")
P("Insertos térmicos en PLA: se colocan a ≈ 190 °C (por debajo de la temperatura a la que el PLA se ablanda en exceso) con una punta para M3. El barreno es 2–4 mm más profundo que el inserto (5.7 mm) para que el plástico desplazado no levante la cara. La tensión máxima por inserto es la de P05 → cabezal: el momento de 16.5 N·m (abuso) sobre un brazo de 64 mm da 129 N por inserto, contra una resistencia a la extracción que se supone conservadoramente en 400 N (n ≈ 3). Se verifica con una probeta: un inserto en un bloque de PLA cargado con peso hasta 20 kg (plan, 05/11).")

def FICHA(code, func, mat, dfm, dims, dfa, mejora, estado, iny):
    H2("Código del componente y nombre"); P(code)
    H2("Función e interfaces con otros componentes"); P(func)
    TBL(["Material y condición", "Cant.", "Fabricar o comprar", "Proceso seleccionado"], [mat], [3.2, 0.8, 1.8, 3.2])
    H2("Aplicación de DFM"); P(dfm)
    H2("Dimensiones y tolerancias críticas y su justificación"); P(dims)
    H2("Aplicación de DFA"); P(dfa)
    H2("Mejora implementada y beneficio esperado"); P(mejora)
    H2("Estado del componente y referencia de CAD plano o fotografía"); P(estado)
    P(iny)

FICHA("P06 · Piñón m = 3, z = 18, b = 25 mm, barreno hex de 1/2\" (×2)",
      "Recibe el par del eje hex C01 y mueve las cremalleras P07. Cada piñón queda entre un balero interior (con separador P15 de 1.2 mm) y el balero de la tapa lateral, dentro de la bolsa del cabezal.",
      ["PLA (V3); V4: acero 1045 tallado y templado", "2", "Fabricar", "FDM, boquilla 0.4; producción: inyección"],
      "Se eligió m = 3 para que el diente impreso con boquilla de 0.4 mm tenga paredes gruesas, y b = 25 mm para cumplir Lewis con 150 N. z = 18 queda arriba del mínimo sin socavado (≈ 17.1 a 20°). Se imprime plano, con la cara del engrane en la cama: el perfil sale de un solo plano XY, sin soportes, con 6 perímetros y 60 % de relleno gyroid. En V3 se imprime en PLA, rígido y exacto; cumple Lewis en el caso extremo con poco margen (14.4 ≤ 15 MPa), por lo que en la V4 industrial se pasa a acero 1045 tallado con flancos templados por inducción (m 2, b 16: σ = 50.6 MPa, n ≈ 3.9). El barreno hex transmite el par sin opresor; los resortes mantienen el par siempre en el mismo sentido, así que el hex queda apoyado en las mismas caras y no hay fretting por inversión de carga. Una marca de fase en un diente permite poner los dos piñones iguales.",
      "Barreno hex de 13.0 mm entre caras en el CAD; el FDM cierra los barrenos ≈ 0.1–0.2 mm, así que el juego real es de ≈ 0.1 mm (≈ 0.8° de giro libre, ≈ 0.4 mm en la línea de paso), que los resortes eliminan al cargar siempre el mismo flanco. Si queda flojo, se reimprime con 12.9. Distancia entre centros: 27 + 0.34 mm hasta la línea de paso de la cremallera, con lo que j ≈ 0.25 mm. Cara de 25 ± 0.2 mm. Juego axial de ≈ 0.4 mm entre separadores.",
      "Entra por el eje en una sola orientación (cualquiera de las 6 caras del hex sirve porque 60° equivalen a 3 dientes). Los dos piñones son la misma pieza, sin versiones izquierda y derecha. Los separadores P15 lo centran en la bolsa. Para desmontarlo se quitan la tapa lateral y el collarín, sin tocar el cabezal.",
      "Cumple Lewis con 150 N (14.4 MPa con un solo piñón) y se elimina el opresor del diseño anterior.",
      "CAD cerrado: P06_pinon_m3z18_x2.stl, Ensamble_C2_arriba.step (E03, E05). Por imprimir.",
      "Inyección de plástico: Aplica. Justificación: engrane de alto volumen potencial; en POM se moldea con baja fricción y buena estabilidad. Ver ficha 5.")

FICHA("P07 · Cremallera m = 3, 11 dientes, b = 25 mm (×2)",
      "Convierte el giro de los piñones en el movimiento vertical del deslizador P08. Se atornillan a los costados del deslizador, a los lados del riel, con los dientes hacia la columna.",
      ["PLA (V3); V4: acero 1045 tallado y templado", "2", "Fabricar", "FDM; producción: inyección"],
      "Se imprime de canto, con el perfil del diente en el plano XY, para que las capas no queden en el pie del diente. 6 perímetros, 60 % de relleno, sin soportes. Las 4 cajas para insertos M3 por pieza salen impresas. Largo de 111.7 mm, con 11 dientes que cubren los 60 mm de carrera más el engrane inicial y final.",
      "Paso π·m = 9.425 mm (error acumulado ≤ 0.1 mm en 11 dientes). La línea de paso debe quedar paralela al riel (±0.1 mm). Ranuras de ±2 mm en el deslizador para sincronizar las dos cremalleras con los piñones.",
      "Las dos cremalleras son la misma pieza. Las ranuras del deslizador absorben la diferencia de fase entre ellas: se aprietan con los dos piñones engranados. 4 M3×20 por cremallera, accesibles desde el frente con llave Allen de 2.5. Para que no se recorran con la vibración: con 0.5 N·m cada M3 da ≈ 830 N de precarga (F = T/(0.2·d)); 4 tornillos × 830 N × μ 0.3 ≈ 1 000 N de fricción contra 333 N de Wt (n ≈ 3). Al final se marca con plumón la posición de cada cremallera respecto a su ranura para detectar si se movió.",
      "La carga se reparte entre dos cremalleras simétricas y no genera momento lateral sobre el riel.",
      "CAD cerrado: P07_cremallera_m3_x2.stl. Por imprimir.",
      "Inyección de plástico: Aplica. Justificación: pieza prismática que abre en una sola dirección, sin contrasalidas; ver su ficha en la sección 5.")

FICHA("P01/P02 · Cabezal (dos mitades), P03/P04 · Tapas laterales, P05 · Placa del carro",
      "El cabezal abraza el perfil 2020 con 6 M5×12 a T-nuts, aloja los 2 baleros interiores y las bolsas de los piñones, y es el resguardo del engrane. Las tapas laterales llevan los baleros exteriores y las horquillas superiores de los resortes. La placa P05 une el carro MGN9H con el frente del cabezal.",
      ["PLA", "1+1 / 1+1 / 1", "Fabricar", "FDM, 5 perímetros, 40 % gyroid"],
      "El cabezal se partió en X = 0 para que cada mitad se imprima sobre la cara de unión, con las bolsas de los piñones hacia arriba y sin soportes. Las tapas se imprimen sobre su cara exterior, con el alojamiento del balero hacia arriba. Se usa PLA por su rigidez, precisión dimensional y disponibilidad. Para limitar la fluencia del PLA bajo la precarga de los baleros, el ajuste es ligero (OD −0.05 mm) y la presión en el alojamiento es baja (3.0 MPa en el balero más cargado). Paredes de 6 mm o más en las zonas de T-nut. Canales de Ø10 para meter la llave en los M5.",
      "Cada mitad lleva su alojamiento interior completo, así que no hay alojamientos partidos. La coaxialidad entre las dos mitades y las tapas se asegura apretando los 4 M3×20 de la unión y los 8 M3×16 de las tapas **con el eje ya metido**: el eje hace de perno de alineación (DFA). El eje queda a Z = 200 mm (cara inferior del cabezal a 130 mm). La cara frontal Y = 63 debe quedar plana para asentar P05. Insertos M3: 4 en el frente y 4 por cara lateral.",
      "Mitades unidas con 4 M3×20 y tuercas en ranuras abiertas. Tapas con 4 M3×16 a insertos por lado. P05 se atornilla al carro (4 M3×8) antes de presentarla. Los 4 M3×12 de P05 al cabezal se aprietan por los barrenos de acceso Ø7 del deslizador, sin desarmar nada. Mantenimiento de los piñones: se quitan la tapa y el collarín.",
      "Un solo bloque rígido sustituye al soporte V2, a la caja del piñón y al resguardo; los piñones quedan encerrados.",
      "CAD cerrado: P01–P05 (STL), E03–E05.",
      "Inyección de plástico: No aplica en esta etapa. Justificación: piezas estructurales de bajo volumen; en producción el cabezal se inyectaría en PA6-GF30 con pared uniforme de 3 mm y nervaduras.")

FICHA("P08 · Deslizador",
      "Lleva el riel MGN9 (10 M3×8 a insertos), las dos cremalleras P07, el dedo de tope P09, las horquillas inferiores de los resortes y la abrazadera del Dremel P16 (2 M5×20 con tuercas).",
      ["PLA", "1", "Fabricar", "FDM, sobre la cara trasera del riel"],
      "Se imprime sobre la cara del riel (Y = 45), que queda plana y es la referencia de rectitud. El cuerpo tiene 16 mm de espesor (Y 29–45); la envolvente de 23 mm incluye el bloque inferior donde se atornilla la abrazadera P16 (Y 22–29). Las ranuras para cremallera, los barrenos de acceso Ø7 y las cajas de tuerca salen impresos. Mide 108 × 210 × 23 mm, dentro de la cama.",
      "Cara del riel plana (se verifica con regla metálica, sin luz). Cara frontal a Y = 29 (radio del Dremel 25 + 4 mm de holgura). Barrenos del riel a paso de 20 mm.",
      "Todos los tornillos se colocan desde el frente o desde atrás con la pieza en el banco, antes de unirla al cabezal. Los barrenos de acceso Ø7 permiten apretar la placa P05 con el deslizador ya montado.",
      "Reúne en una sola pieza el riel, las cremalleras, los resortes y el tope; elimina los muñones de la V2.",
      "CAD cerrado: P08_deslizador.stl.",
      "Inyección de plástico: No aplica. Justificación: pieza estructural de prototipo.")

FICHA("P09, P10, P11 · Dedo de tope, socket del perfil y bloque de tope de profundidad",
      "El dedo P09 (fijo al deslizador) toca arriba la cara inferior del cabezal, abajo el bloque P11 o el socket P10. El socket fija el perfil a la base. El bloque se sujeta en la ranura lateral del perfil con un M5×16 y una T-nut.",
      ["PLA", "1 / 1 / 1", "Fabricar", "FDM"],
      "El dedo se imprime de costado para que la flexión quede en el plano de capa (7.8 MPa con 300 N). El socket se imprime de pie y usa los mismos barrenos de la base. El bloque es macizo, de 12 × 20 × 22 mm, con caja para la cabeza del M5. Resistencia ante el golpe del dedo (300 N en el abuso): aplastamiento 300/(12 × 20) = 1.3 MPa; la T-nut M5 apretada a 1.5 N·m da ≈ 1 500 N de precarga y ≈ 450 N de fricción (μ 0.3) contra 300 N (n ≈ 1.5). Si el bloque se recorre, se agrega una segunda T-nut.",
      "La cara superior del dedo (Z 130) define la posición arriba. Profundidad = 100 mm − altura de la cara superior del bloque (0–48 mm). Sin bloque, el tope duro está a 60 mm.",
      "El tope de profundidad se ajusta con una sola llave Allen de 4 mm, sin herramientas de medición: se presenta la broca y se aprieta el bloque.",
      "Topes definidos en los tres puntos: carrera repetible y protección del riel y de la mesa.",
      "CAD cerrado: P09, P10 y P11 (STL).",
      "Inyección de plástico: No aplica.")

FICHA("P12–P15 · Volante R60, perillas, collarines y separadores",
      "Interfaz con el operador. El volante entra en cualquier punta del eje hex y se fija con el collarín exterior P12. Las perillas P14 se atornillan con M5×20 y tuerca. Hay 3 collarines P12: dos van pegados a cada tapa lateral y fijan el eje axialmente, y el tercero, por fuera, retiene el volante. Hay 4 separadores P15: dos por piñón, uno de cada lado, entre el piñón y el anillo interior de cada balero.",
      ["PLA (producción del volante: PA6-GF30)", "1 / 3 / 3 / 4", "Fabricar", "FDM; producción: inyección"],
      "Volante plano, cara exterior abajo, con las cajas de tuerca arriba; rayos de 16 × 10 mm, 6 perímetros y 50 % de relleno. Las perillas se imprimen de pie, con el redondeo arriba. Los collarines llevan un prisionero M3×8 sobre una cara plana del hex, con tuerca en ranura abierta. Los separadores de 1.2 mm sustituyen a bujes que habrían quedado en voladizo.",
      "Barreno hex de 13.0 mm. R = 60 mm al centro de la perilla. Juego del collarín contra la tapa de 0.3 mm.",
      "Para cambiar de lado solo se quitan el collarín y el volante y se pasan a la otra punta, sin reimprimir. Usa una sola llave Allen para todo el conjunto.",
      "Volante reversible; las perillas giran en X 81–117 mm, lejos del Dremel y de las piezas fijas.",
      "CAD cerrado: P12–P15 (STL).",
      "Inyección de plástico: Aplica para P13 y P14. Justificación: piezas de manipulación de alto volumen; ver fichas en la sección 5.")

FICHA("P16 · Abrazadera del Dremel 8250 y P17 · Buje roscado 3/4\"-12",
      "Sujetan el Dremel 8250 al deslizador P08 y permiten orientarlo. El buje P17 se enrosca en la nariz del Dremel (3/4\"-12) hasta que asienta el hombro; el buje gira dentro de la abrazadera P16 hasta que los botones y el indicador quedan hacia el frente, y un M4×20 cierra la abrazadera. P16 se atornilla por abajo al deslizador con los mismos 2 M5×20 y barrenos (X ±18, Y 32) que el montaje 05.",
      ["PLA", "1 / 1", "Fabricar", "FDM; P16 con la ceja sobre la cama, P17 de pie; sin soportes"],
      "P16 se imprime en la posición del ensamble: el anillo baja hasta la cama, así que no hay voladizos; el labio superior que detiene al buje es un cono a 45°, que se imprime sin soportes. P17 copia la rosca del montaje 05 (menor Ø17.2, mayor Ø19.4), que ya se imprimió y probó con la rosca del Dremel. Pared del anillo: (44 − 34.4)/2 = 4.8 mm. Ranura de 2 mm al frente para que el anillo cierre sobre el buje.",
      "Buje Ø34.0 en barreno Ø34.4: 0.2 mm de holgura radial para girarlo a mano; el M4 la cierra. El buje sobresale 1.0 mm sobre P16 para que el hombro del Dremel apoye en el buje y no en la abrazadera. Barrenos M5 en las mismas posiciones que el montaje 05 (±0.1). Distancia de la espalda del Dremel 8250 (23.5 mm del eje) al deslizador (29 mm): 5.5 mm libres.",
      "Orientación sin calzas ni medición: se gira el Dremel con el buje y se aprieta un solo tornillo. El buje entra por abajo y su cono asienta en el labio, así que el empuje del barrenado (hacia arriba) lo toma el labio y no la fricción. Para cambiar la orientación o quitar el Dremel solo se afloja el M4. La abrazadera usa los barrenos del montaje anterior, sin cambiar el deslizador.",
      "El Dremel 8250 queda con los botones y el indicador de batería hacia el frente, a la vista del operador. Capacidad: el M4 a 1 N·m da ≈ 1 250 N de precarga; con μ = 0.3 sujeta ≈ 750 N y ≈ 13 N·m de giro, contra ≈ 0.1 N·m del motor.",
      "CAD cerrado: P16_montaje_8250.stl, P17_buje_roscado_8250.stl (E13, Figuras 1b y 1c).",
      "Inyección de plástico: No aplica en esta etapa. Justificación: piezas de sujeción de prototipo.")
IMG2(R + "09_montaje_8250.png", R + "10_montaje_explotado.png", 2.6, "Figura 1b. Abrazadera P16 y buje P17 con el Dremel 8250.", "Figura 1c. P16 (abajo) y P17 (arriba) separados.")

FICHA("C01, C02 · Eje hexagonal de 1/2\" y baleros hex bridados (comerciales)",
      "C01 transmite el par del volante a los dos piñones. C02 (4 piezas: 2 en el bloque central con la ceja hacia afuera y 1 en cada tapa con la ceja hacia adentro) soportan el eje.",
      ["Eje hex FRC del inventario de robótica (aluminio o acero; se identifica con imán y peso). Se calcula con Al 6061-T6, el caso más débil; balero REV-21-1915 / AndyMark am-2986 / WCP (OD 28.58 × 7.94)", "1 / 4", "Comprar (lo presta el equipo de robótica)", "Corte con segueta a 185 mm y desbarbado con lima"],
      "Son componentes estándar de FRC disponibles en el equipo, así que no hay que comprar nada. La única operación es cortar y desbarbar. El hex elimina el plano en D y el opresor.",
      "Largo de 185 ± 1 mm. Hex de 12.7 mm entre caras. Alojamiento del balero a presión de Ø28.53 con la ceja apoyada en una cara plana.",
      "Los baleros se meten con prensa sobre el anillo exterior y la ceja sirve de tope axial. El eje entra desde cualquier lado.",
      "Con Al 6061-T6, n ≈ 5.0 en el punto más cargado (Anexo A2); con 7075-T6 n ≈ 9 y con acero n ≥ 10. No depende de un eje impreso.",
      "Por recibir de robótica (lista enviada).",
      "Inyección de plástico: No aplica. Justificación: elementos comerciales metálicos.")

FICHA("C03–C08 · Riel MGN9H, perfil 2020, base, Dremel 8250, resortes y tornillería",
      "C03 es el riel MGN9 de 200 mm con su carro MGN9H. C04 es el perfil 2020 × 295 mm (conservado). C05 es la base (conservada). C06 es el Dremel 8250 (rosca de nariz 3/4\"-12); el montaje 05 anterior se retira y lo sustituyen P16 y P17. C07 son los resortes de extensión del kit. C08 es la tornillería: 63 tornillos (M3×8 ×17, M3×12 ×6, M3×16 ×10, M3×20 ×12, M4×20 ×4, M5×12 ×6, M5×16 ×3, M5×20 ×5), 20 tuercas (M3 ×11, M4 ×4, M5 ×5), 30 insertos M3 y 9 T-nuts M5: 122 piezas en total.",
      ["Acero / Al / PLA / acero para resorte", "Ver BOM", "Existente", "Selección comercial"],
      "Se usó el inventario del equipo: ningún tornillo pasa de 20 mm y la suma de espesores de cada unión está verificada en la BOM. Solo se piden a robótica los insertos y las T-nuts que falten.",
      "Riel paralelo a la columna ≤ 0.1 mm en 100 mm. El carro no se saca del riel.",
      "Usa tres llaves Allen (2.5, 3 y 4 mm). Los resortes se enganchan en pernos M3×16 que se cambian de agujero para ajustar la precarga.",
      "Se reutilizan la base y el perfil; las compras son mínimas.",
      "Existentes (E01). Hoja BOM «Componentes».",
      "Inyección de plástico: No aplica.")

# ===================================================================
H1("5 Ficha de diseño para inyección de plástico")
P("Piezas propuestas para inyección desde el avance 2: P06 piñón y P13 volante. En este avance se agregan P07 cremallera y P14 perilla. Las fichas definen la geometría de molde; la verificación de desmoldeo con el análisis de ángulo de salida se hace sobre el modelo del molde. Estas fichas describen una línea económica en plástico inyectado; la V4 industrial usa acero en el engrane y zamak inyectado a presión en el volante (sección 5, al final). El prototipo se imprime en 3D; abajo se documentan las diferencias.")
H2("Código y nombre de la pieza"); P("P06 · Piñón m = 3, z = 18, b = 25 mm (aplica también a la cremallera P07)")
H2("Polímero propuesto y justificación según carga rigidez desgaste y temperatura")
P("POM homopolímero (Delrin): coeficiente de fricción ≈ 0.2 sin lubricante, buena resistencia a la fatiga y al desgaste de engranes, y baja absorción de humedad, que le da estabilidad dimensional. Sy ≈ 70 MPa y resistencia a la fatiga de engranes ≈ 30 MPa a 10⁶ ciclos, frente a 14.4 MPa de diseño (n ≈ 2.1 a fatiga). Trabaja a menos de 40 °C, lejos del motor, y su límite de servicio continuo es de unos 90 °C.")
TBL(["Aspecto", "Propuesta y justificación", "Evidencia o pendiente"], [
    ["Espesor nominal y uniformidad", "Corona de 6 mm bajo la raíz (2·m), alma de 5 mm al centro de la cara y cubo de 5 mm de pared alrededor del hex. Ningún espesor supera 1.5 veces el nominal (el prototipo es macizo).", "Definido; sección en el modelo del molde"],
    ["Ángulos de desmoldeo", "1° en las caras del alma y del cubo. El perfil del diente va a 0°, como es práctica normal en engranes rectos: al contraerse, el POM se separa de la cavidad exterior de los dientes y se aprieta sobre el macho hex, así que la pieza sale con la camisa expulsora empujando el cubo y los flancos no se rayan (cavidad pulida). Apertura paralela al eje.", "Definido; verificación en el CAD del molde"],
    ["Radios y esquinas", "R = 0.38·m = 1.1 mm en la raíz del diente (baja la concentración de esfuerzos); R = 1 mm en las uniones alma–cubo y alma–corona; esquinas del hex con R = 0.5 mm.", "Definido"],
    ["Nervaduras", "6 radiales de 3 mm (60 % del alma), de altura hasta la corona y alineadas con los puntos de inyección.", "Definido"],
    ["Postes o bosses", "No hay: el par entra por el hex moldeado con un macho fijo y se elimina el boss del opresor.", "—"],
    ["Partición, entrada y expulsión", "Partición en una cara del engrane, con los dientes en una sola mitad del molde. Molde de 3 placas con 3 entradas puntuales sobre el alma a 120°, para un llenado simétrico de los dientes. Expulsión con camisa alrededor del macho hex y 3 botadores en el alma.", "Definido"],
    ["Contrasalidas", "Ninguna: dientes rectos y barreno hex en la dirección de apertura.", "—"],
], [1.8, 5.4, 1.8])
H2("Riesgos de rechupes alabeo llenado o atrapamiento de aire y acciones")
P("Rechupes en el cubo y en la corona si se dejara macizo: se uniforma el espesor con alma y nervaduras. Alabeo por la contracción del POM (≈ 2 %): enfriamiento simétrico y entradas a 120°; la cavidad y el macho hex se compensan por contracción. Aire atrapado en las puntas de los dientes: venteos de 0.015–0.02 mm en la línea de partición frente a cada diente (el POM rebaba arriba de ≈ 0.03 mm, así que el venteo no deja rebaba).")
H2("Diferencias entre el prototipo y la pieza destinada a inyección")
P("El prototipo es macizo, en PLA, con 6 perímetros. La pieza inyectada tendrá alma de 5 mm con nervaduras, radio de raíz de 1.1 mm y hex moldeado. El perfil del diente es el mismo (m = 3, 20°, z = 18).")

H2("Código y nombre de la pieza"); P("P07 · Cremallera m = 3, 11 dientes, b = 25 mm")
H2("Polímero propuesto y justificación según carga rigidez desgaste y temperatura")
P("POM (mismo material que el piñón, para que el par POM–POM trabaje sin lubricante con desgaste bajo y parejo). σ = 9.2 MPa de diseño contra ≈ 30 MPa de fatiga (n ≈ 3.3). Temperatura ambiente.")
TBL(["Aspecto", "Propuesta y justificación", "Evidencia o pendiente"], [
    ["Espesor nominal y uniformidad", "Base de 8 mm vaciada por atrás con 3 bolsas entre los 4 bosses; pared de 3 mm bajo la raíz del diente.", "Definido"],
    ["Ángulos de desmoldeo", "1° en las paredes de las bolsas traseras; dientes a 0° en la mitad fija (salen en dirección del ancho de cara).", "Definido; verificación en el CAD del molde"],
    ["Radios y esquinas", "R = 1.1 mm en la raíz del diente; R = 0.5 mm en aristas exteriores; R = 1 mm al pie de los bosses.", "Definido"],
    ["Nervaduras", "Las paredes entre bolsas actúan como nervaduras de 2 mm (60 % de la pared).", "Definido"],
    ["Postes o bosses", "4 bosses para inserto M3 moldeado (o para insertar en caliente después): Ø diámetro exterior 7 mm, pared 1.5 mm, unidos a la pared con nervaduras.", "Definido"],
    ["Partición, entrada y expulsión", "Partición en la cara trasera; dientes en la mitad fija. Entrada de abanico en un extremo, para que el flujo recorra los dientes a lo largo. Expulsión con 4 botadores sobre los bosses.", "Definido"],
    ["Contrasalidas", "Ninguna: los dientes y las bolsas abren en la misma dirección.", "—"],
], [1.8, 5.4, 1.8])
H2("Riesgos de rechupes alabeo llenado o atrapamiento de aire y acciones")
P("Alabeo a lo largo (pieza de 112 mm): base vaciada con espesor uniforme y enfriamiento de los dos lados. Rechupe en los bosses: pared de 1.5 mm. Aire en el extremo opuesto a la entrada: venteo de 0.015 mm.")
H2("Diferencias entre el prototipo y la pieza destinada a inyección")
P("El prototipo es macizo, impreso de canto, con insertos colocados con cautín; la pieza inyectada es vaciada, con bosses y venteos.")

H2("Código y nombre de la pieza"); P("P13 · Volante de 3 rayos R = 60 mm")
H2("Polímero propuesto y justificación según carga rigidez desgaste y temperatura")
P("PA6 con 30 % de fibra de vidrio (o ABS si se busca menor costo). Da rigidez para que los rayos no flexionen con 150 N en la perilla y tiene tenacidad al impacto. Trabaja a temperatura ambiente y solo se desgasta por el contacto con la mano.")
TBL(["Aspecto", "Propuesta y justificación", "Evidencia o pendiente"], [
    ["Espesor nominal y uniformidad", "Rayos en U de 16 × 10 mm con paredes de 3 mm y nervadura central de 1.8 mm (el prototipo los tiene macizos). Cálculo de la sección inyectada: I ≈ 2 830 mm⁴, W ≈ 354 mm³ → con 150 N a 40 mm, σ = 6 000/354 = 16.9 MPa contra ≈ 110 MPa del PA6-GF30 acondicionado (n ≈ 6.5). Cubo de 4 mm de pared alrededor del hex, con 6 nervaduras.", "Definido (Anexo A2)"],
    ["Ángulos de desmoldeo", "1.5° en rayos y cubo; apertura paralela al eje del volante.", "Definido; verificación en el CAD del molde"],
    ["Radios y esquinas", "R = 3 mm en la unión rayo–cubo (zona de máximo momento) y R = 1 mm en las aristas que toca la mano.", "Definido"],
    ["Nervaduras", "Nervadura central en cada rayo de 1.8 mm (60 %) y altura ≤ 3 veces el espesor.", "Definido"],
    ["Postes o bosses", "Boss de la perilla: tuerca M5 moldeada como inserto, pared de 2.5 mm y unida al rayo con 2 nervaduras.", "Definido"],
    ["Partición, entrada y expulsión", "Plano de la cara plana del volante; molde de 2 placas. Entrada submarina en el cubo para un flujo radial simétrico. Expulsión por botadores en el cubo y en el extremo de cada rayo.", "Definido"],
    ["Contrasalidas", "Las perillas serían contrasalida; se moldean aparte, partidas en su ecuador.", "—"],
], [1.8, 5.4, 1.8])
H2("Riesgos de rechupes alabeo llenado o atrapamiento de aire y acciones")
P("Rechupe en el cubo: se aligera con nervaduras y espesor uniforme. Alabeo de los rayos por la orientación de la fibra: entrada central con flujo radial simétrico. Aire atrapado en el extremo de los rayos: venteo en el último punto de llenado.")
H2("Diferencias entre el prototipo y la pieza destinada a inyección")
P("El prototipo usa rayos macizos de 16 × 10 mm con tuercas en cajas impresas. La versión inyectada usa rayos en U con nervadura, tuerca moldeada y pomos de dos mitades.")

H2("Código y nombre de la pieza"); P("P14 · Perilla del volante")
H2("Polímero propuesto y justificación según carga rigidez desgaste y temperatura")
P("PP copolímero o ABS: buen tacto, tenacidad al impacto y bajo costo. La carga es solo la de la mano (150 N) y la transmite el tornillo M5, no la perilla.")
TBL(["Aspecto", "Propuesta y justificación", "Evidencia o pendiente"], [
    ["Espesor nominal y uniformidad", "Cuerpo hueco de pared de 2.5 mm, con un tubo central para el tornillo.", "Definido"],
    ["Ángulos de desmoldeo", "1° exterior y 1.5° interior; apertura a lo largo del eje de la perilla.", "Definido"],
    ["Radios y esquinas", "R = 4 mm en la punta (al tacto) y R = 1 mm interior.", "Definido"],
    ["Nervaduras", "4 nervaduras de 1.5 mm entre el tubo central y la pared.", "Definido"],
    ["Postes o bosses", "Tubo central de Ø9.5/Ø5.3 para el M5, unido por las nervaduras.", "Definido"],
    ["Partición, entrada y expulsión", "Partición en la base; macho para el hueco; entrada puntual en la base; expulsión con placa extractora en la base.", "Definido"],
    ["Contrasalidas", "Ninguna (el redondeo de la punta queda en la cavidad).", "—"],
], [1.8, 5.4, 1.8])
H2("Riesgos de rechupes alabeo llenado o atrapamiento de aire y acciones")
P("Rechupe en la unión de nervaduras con la pared: nervaduras al 60 %. Aire atrapado en la punta: venteo en la cavidad de la punta.")
H2("Diferencias entre el prototipo y la pieza destinada a inyección")
P("El prototipo es macizo con 4 perímetros; la pieza inyectada es hueca con nervaduras.")

H2("V4 industrial: materiales y procesos de producción")
P("La V4 conserva la cinemática validada en la V3 (doble piñón–cremallera, guía lineal y volante de 3 rayos) y la lleva a procesos de producción en serie, para ≈ 1 000 piezas al año. El modelo, los cálculos en acero y el costeo están en la memoria de cálculo (sección 10) y en la presentación.")
TBL(["Pieza V4", "Material", "Proceso", "Por qué"], [
    ["Base", "Hierro gris ASTM A48 Cl. 30", "Fundición en arena; mesa fresada con 4 ranuras en T", "Masa (7 kg) y amortiguamiento de vibración"],
    ["Columna", "Acero 1045 Ø30 h8, cromo duro", "Barra rectificada", "17 veces más rígida que el perfil 2020"],
    ["Cabezal", "Aluminio A356-T6", "Molde permanente + CNC en alojamientos", "Una pieza sustituye 5 impresas; abraza la columna"],
    ["Piñones y cremalleras", "Acero 1045, temple por inducción", "Tallado y fresado", "Lewis 50.6 MPa (n ≈ 3.9); contacto 444 MPa (n ≈ 2.5)"],
    ["Eje", "Acero 4140 bonificado", "Torneado y cuñeros", "n ≈ 6.6 con la concentración del cuñero"],
    ["Deslizador", "Aluminio 6061-T6", "CNC; abrazadera del Dremel integrada", "Une 2 piezas de la V3 en una"],
    ["Volante y perillas", "Zamak 3 / baquelita", "Inyección a presión / comercial DIN 39", "Volumen alto, acabado cromado"],
    ["Retorno", "Fleje SAE 1095, 10 × 0.6 mm", "Resorte espiral en caja", "Sustituye los resortes externos; 8 N en la mano al fondo"],
], [1.6, 2.2, 2.6, 2.6])

# ===================================================================
H1("6 Ensamble y documentación técnica")
H2("Secuencia de ensamble y mejoras de DFA del conjunto")
P("Secuencia de la V3 (detallada en Manual_armado_V3.pdf: 29 páginas, 14 pasos divididos en subpasos, cada uno con imágenes etiquetadas, lista de material y lista de verificación): (1) colocar los 30 insertos M3 y cortar el eje a 185 mm; (2) montar el socket P10 en la base y el perfil con 2 M5×16; (3) atornillar la placa P05 al carro MGN9H sin sacarlo del riel; (4) en el deslizador, atornillar el riel, las cremalleras (apriete suave) y el dedo; (5) meter el buje P17 en la abrazadera P16, atornillarla al deslizador, enroscar el Dremel 8250, girarlo con el buje hasta que los botones queden al frente y apretar el M4; (6) unir las mitades del cabezal y fijarlo en el perfil con 6 M5×12 (eje a Z = 200); (7) meter los baleros interiores; (8) colocar separadores, piñones en fase y eje; (9) colocar tapas laterales y collarines; (10) unir el deslizador al cabezal apretando P05 por los barrenos Ø7 y sincronizar las cremalleras en sus ranuras; (11) montar el volante del lado elegido; (12) medir k y colgar los resortes; (13) colocar el bloque de tope; (14) prueba de 20 ciclos.")
P("Mejoras de DFA del conjunto: los dos piñones, las dos cremalleras y los tres collarines son piezas iguales; cada pieza tiene una sola orientación de montaje; el ajuste es por ranuras, sin calzas; se usan 3 llaves Allen; ningún tornillo pasa de 20 mm; ningún barreno se perfora en el taller; el volante cambia de lado sin herramientas especiales; el mantenimiento de los piñones se hace por las tapas; las piezas retiradas de la V2 se documentan en la BOM.")
IMG2(R + "01_ensamble_arriba.png", R + "02_ensamble_abajo.png", 3.0, "Figura 1 (E03). Ensamble C2 arriba (home).", "Figura 2 (E03). Ensamble C2 abajo (carrera 60 mm).")
IMG2(R + "04_explosionado.png", R + "05_corte_engrane.png", 3.3, "Figura 3 (E04). Vista explosionada P01–P15.", "Figura 4 (E05). Engrane con el cabezal derecho y la tapa ocultos.")
TBL(["Código", "Componente", "Cant.", "Material o especificación", "Plano o archivo y revisión"], [
    ["P01 / P02", "Cabezal, mitades derecha e izquierda", "1 + 1", "PLA", "P01_cabezal_derecho.stl / P02_cabezal_izquierdo.stl · C2"],
    ["P03 / P04", "Tapas laterales (balero exterior + horquilla de resortes)", "1 + 1", "PLA", "P03 / P04 .stl · C2"],
    ["P05", "Placa del carro MGN9H", "1", "PLA", "P05_placa_carro.stl · C2"],
    ["P06", "Piñón m 3, z 18, b 25, hex 1/2\"", "2", "PLA (V4: acero 1045 tallado)", "P06_pinon_m3z18_x2.stl · C2"],
    ["P07", "Cremallera m 3, 11 dientes, b 25", "2", "PLA (V4: acero 1045 tallado)", "P07_cremallera_m3_x2.stl · C2"],
    ["P08", "Deslizador", "1", "PLA", "P08_deslizador.stl · C2"],
    ["P09", "Dedo de tope", "1", "PLA", "P09_dedo_tope.stl · C2"],
    ["P10", "Socket del perfil", "1", "PLA", "P10_socket_perfil.stl · C2"],
    ["P11", "Bloque de tope de profundidad", "1", "PLA", "P11_bloque_tope.stl · C2"],
    ["P12", "Collarín hex con prisionero M3", "3", "PLA", "P12_collarin_x3.stl · C2"],
    ["P13", "Volante de 3 rayos R60", "1", "PLA (prod.: PA6-GF30)", "P13_volante.stl · C2"],
    ["P14", "Perilla", "3", "PLA", "P14_perilla_x3.stl · C2"],
    ["P15", "Separador hex de 1.2 mm", "4", "PLA", "P15_separador_x4.stl · C2"],
    ["C01", "Eje hex de 1/2\" × 185 mm", "1", "FRC de robótica; cálculo con Al 6061-T6 (caso más débil)", "BOM · Componentes"],
    ["C02", "Balero hex bridado de 1/2\" (28.58 × 7.94)", "4", "REV-21-1915 / am-2986 / WCP", "BOM · Componentes"],
    ["C03", "Riel MGN9 de 200 mm + carro MGN9H", "1", "Acero, comercial", "Hoja del fabricante"],
    ["C04 / C05", "Perfil 2020 × 295 mm y base", "1 / 1", "Al 6063-T5 / existente", "Conservados"],
    ["P16", "Abrazadera del Dremel 8250", "1", "PLA", "P16_montaje_8250.stl · V3"],
    ["P17", "Buje roscado 3/4\"-12 giratorio", "1", "PLA", "P17_buje_roscado_8250.stl · V3"],
    ["C06", "Dremel 8250 (12 V, 244 × 54 × 47 mm, 590 g)", "1", "Comercial", "Ficha del fabricante"],
    ["C07", "Resortes de extensión del kit", "2–4", "Acero para resorte", "Por medir k"],
    ["C08", "63 tornillos ≤ 20 mm, 20 tuercas, 30 insertos M3, 9 T-nuts M5", "122", "Acero / latón", "BOM_Prensa_Dremel_C2.xlsx · Tornillería"],
], [1.1, 3.0, 0.8, 2.0, 3.1])
H2("Masa y tiempo de impresión por pieza")
_I = json.load(open("/home/claude/prensa/out/piezas_info.json"))
_Q = {"P06": 2, "P07": 2, "P12": 3, "P14": 3, "P15": 4}
_rows, _tg = [], 0
for _k, _v in _I.items():
    _c = _k[:3]; _n = _Q.get(_c, 1); _f = 0.6 if _c in ("P06", "P07") else (1.0 if _c == "P17" else 0.5)
    _g = _v["vol_cm3"] * 1.24 * _f; _tg += _g * _n
    _rows.append([_c, str(_n), " × ".join(f"{x:.0f}" for x in _v["size"]), f"{_g:.0f}", f"{_g*_n:.0f}", f"{_g*_n/25:.1f}"])
_rows += [["Total", "", "", "", f"{_tg:.0f}", f"{_tg/25:.1f}"], ["Con 10 % de margen (bordes, purga, fallas)", "", "", "", f"{_tg*1.1:.0f}", f"{_tg*1.1/25:.1f}"]]
TBL(["Pieza", "Cant.", "Tamaño de impresión (mm)", "g c/u", "g total", "h total"], _rows, [1.6, 0.8, 2.6, 1.2, 1.4, 1.4])
P("Supuestos: PLA de 1.24 g/cm³; factor de llenado 0.5 (5 perímetros y 40 % de relleno), 0.6 en piñones y cremalleras (6 perímetros y 60 %) y 1.0 en el buje P17; rendimiento de 25 g/h. Sin soportes ni balsa. El laminador da el valor final.")
H2("Pares y orden de apriete")
TBL(["Unión", "Par (N·m)", "Orden y nota"], [
    ["M3 en inserto (placa, tapas, riel, cremalleras)", "0.5", "En cruz; el riel desde el centro hacia los extremos."],
    ["M3×20 con tuerca (unión de mitades)", "0.4", "Con el eje metido, para alinear los alojamientos."],
    ["Prisionero M3×8 de collarín", "0.4", "Sobre una cara plana del hex, con 0.3 mm de juego contra la tapa."],
    ["M4×20 del dedo", "1.0", "De arriba hacia abajo."],
    ["M5 a T-nut (cabezal, socket, bloque)", "1.5", "Primero los frontales y luego los laterales, con el cabezal a escuadra."],
    ["M5×20 de la abrazadera P16 y de las perillas", "1.5", "Hasta asentar, sin aplastar el PLA."],
    ["M4×20 de apriete de la abrazadera P16", "1.0", "Después de orientar el Dremel con los botones al frente."],
], [3.4, 1.0, 4.6])
P("Los pares son bajos a propósito: en PLA un par mayor aplasta la pieza o barre el inserto. Se reaprietan después de 2 h de uso, cuando el plástico se asienta.")
H2("Revisión de interferencias")
P("Se intersectaron todas las piezas, sólido contra sólido, en 7 posiciones de la carrera (0, 10, 20, 30, 40, 50 y 60 mm), con los piñones, el eje, los collarines y el volante girados dz/r en cada posición (E14). Resultado: ninguna interferencia; el único contacto es el del dedo con el bloque de tope, que empieza a los 38 mm con el bloque de ejemplo y es su función. Sin bloque, el dedo toca el socket a los 60 mm. Las cabezas de tornillo, los resortes y el cable del Dremel no están modelados como sólidos: las cabezas quedan dentro de cajas con +0.5 mm de holgura y los resortes y el cable se revisan en el ensamble con la lista del manual (pasos 10 a 14).")

# ===================================================================
H1("7 Fabricación pruebas y seguridad")
TBL(["Pieza o sistema", "Trabajo o prueba", "Resultado frente al criterio", "Evidencia"], [
    ["V2 completa", "Impresión, ensamble y prueba manual de subida y bajada", "El rodillo impreso se desgasta y frena, la pared de 4.7 mm flexiona y faltaban barrenos y anclajes. NO ACEPTADO, lo que dio origen a la V3.", "E01, E02"],
    ["Ensamble V3 (CAD)", "Interferencias por intersección de sólidos en 7 posiciones (cada 10 mm), con piñones, eje y volante girados según el avance", "Criterio: 0 mm³ salvo contactos intencionales. Resultado: ninguna interferencia. ACEPTADO.", "E06, E14"],
    ["P06/P07 (CAD)", "Holgura normal entre flancos a lo largo de la carrera", "Criterio: ≥ 0.1 mm por flanco. Resultado: 0.118 mm. ACEPTADO.", "E06"],
    ["Uniones (BOM)", "Suma de espesores de cada tornillo", "Criterio: largo ≤ 20 mm con rosca suficiente. Resultado: las 16 uniones cumplen. ACEPTADO.", "E09"],
    ["C07 resortes", "Medición de k con 1 L y 2 L de agua y vernier", "Criterio: ≥ 12 N arriba y ≤ 25 N en la perilla abajo.", "05/11/2026 (E12)"],
    ["Insertos M3 en PLA", "Probeta: inserto en bloque de PLA cargado con pesas hasta 20 kg (196 N)", "Criterio: sin extracción ni giro a 196 N (n ≥ 1.5 sobre 129 N).", "05/11/2026 (E12)"],
    ["Resguardo del engrane", "Medir con vernier la abertura por la que entra cada cremallera al cabezal y la distancia al punto de engrane", "Criterio ISO 13857 (ranura): e ≤ 6 mm → ≥ 10 mm al engrane; 6 < e ≤ 8 mm → ≥ 20 mm. Si no cumple, se agrega una lengüeta impresa.", "05/11/2026 (E12)"],
    ["Base", "Empuje lateral de 50 N a 300 mm de altura con la base sujeta por 2 prensas C", "Criterio: sin desplazamiento ni levantamiento de la base.", "Tras el ensamble"],
    ["P06/P07", "Juego entre dientes con laina", "Criterio: 0.2–0.3 mm sin trabado en toda la carrera.", "05/11/2026 (E12)"],
    ["Conjunto C2", "Fuerza en la perilla con dinamómetro", "Criterio: ≤ 25 N para bajar con resortes; retorno completo sin ayuda.", "12/11/2026"],
    ["Conjunto C2", "Perpendicularidad de la broca con escuadra e indicador", "Criterio: ≤ 0.5° respecto a la mesa.", "12/11/2026"],
    ["Conjunto C2", "Barrenado de prueba en MDF de 3 mm, broca de Ø2 a 15 000 rpm", "Criterio: barreno pasante, sin vibración ni desplazamiento de la base; tope de profundidad repetible ±0.5 mm.", "12/11/2026"],
], [1.5, 2.6, 3.4, 1.5])
P("Métodos e instrumentos: interferencias con CadQuery (intersección booleana y volumen del sólido común; sweep.py). Juego con juego de lainas de 0.05–1.00 mm. Fuerza con dinamómetro de resorte de 0–50 N en la perilla, verificado antes de usarlo con una masa conocida (1 L de agua = 9.81 N). Escuadra con escuadra de combinación e indicador de carátula de 0.01 mm. k colgando masas conocidas y midiendo con vernier digital de 0.01 mm, puesto en cero antes de cada serie. Cada medición se repite 3 veces y se reporta el promedio.")
H2("Registro de verificación de la V3 (se llena en la entrega del 05/11/2026)")
TBL(["Verificación", "Criterio de aceptación", "Medido", "OK / No", "Verificó"], [
    ["Barreno hex de P06, P12, P13 y P15 (entre caras)", "12.8–13.0 mm; el eje entra a mano", "", "", "I. Olivares"],
    ["Alojamientos de balero (P01, P02, P03, P04)", "Ø28.45–28.58; el balero entra con prensa", "", "", "I. Olivares"],
    ["Espesor de P05 y planitud de la cara del riel en P08", "8.0 ± 0.2; luz ≤ 0.1 con regla", "", "", "I. Olivares"],
    ["Eje cortado", "185 ± 1 mm, sin rebaba", "", "", "I. Olivares"],
    ["Giro del eje con tapas y collarines", "Gira con una mano, juego axial ≤ 0.5 mm", "", "", "I. Olivares"],
    ["Carrera completa sin resortes", "60 mm sin puntos duros", "", "", "I. Olivares"],
    ["Juego entre dientes (ambos piñones)", "0.2–0.3 mm", "", "", "I. Olivares"],
    ["k de cada resorte", "Valor medido (N/mm)", "", "", "C. Escamilla"],
    ["Retorno con resortes", "Sube solo desde cualquier punto", "", "", "I. Olivares"],
    ["Orientación del Dremel 8250", "Botones al frente; con el M4 apretado el buje no gira", "", "", "I. Olivares"],
], [3.0, 2.6, 1.2, 1.0, 1.2])
P("Las fotos de las piezas impresas, del ensamble y de este registro firmado se agregan como evidencia E12.")
TBL(["Riesgo identificado", "Medida de control", "Estado y verificación"], [
    ["Atrapamiento de dedos en el engrane", "Los piñones quedan dentro de la bolsa del cabezal y las tapas laterales (resguardo integrado). Los dientes de la cremallera miran hacia la columna, entre el deslizador y el cabezal. Abertura del resguardo según ISO 13857 (ver pruebas).", "Verificado en CAD (Fig. 4); medición en la pieza impresa (Ian)"],
    ["Pellizco entre el dedo y los topes", "Topes en la parte trasera, junto al perfil, lejos de las perillas. Las perillas giran en X 81–117 mm, fuera de toda pieza.", "Verificado en CAD (Carlos)"],
    ["Proyección de viruta o broca rota", "Lentes de seguridad obligatorios; ≤ 20 000 rpm para brocas ≤ 3 mm; brocas en buen estado.", "Procedimiento de uso (Ian)"],
    ["Pieza girando con la broca", "Sujetar la pieza con prensas; nunca con la mano debajo de la broca.", "Procedimiento de uso (Ian)"],
    ["Volteo o desplazamiento", "Base fijada al banco con 2 prensas C (cada una aprieta ≥ 500 N, más que suficiente para 50 N laterales); perfil a escuadra con el socket nuevo.", "Prueba de empuje lateral y de barrenado (Ian)"],
    ["Sobrecarga del riel MGN9H", "La fuerza máxima la limita la mano: 150 N en la perilla dan 333 N en la broca y 16.5 N·m, por debajo de M₀Y = 18.6 N·m (n₀ = 1.13). En uso normal n₀ ≈ 6–9. Además: advertencia en el manual de no recargarse con la broca atorada y uso del tope de profundidad para no golpear la mesa.", "Anexo A3; manual"],
    ["Caída del husillo", "Resortes con ≥ 12 N arriba; pernos con tuerca; tope superior mecánico.", "Prueba de retorno (Ian)"],
    ["Eléctrico", "Cable del Dremel guiado lejos del volante; desconectar antes de cambiar broca o ajustar el tope.", "Revisión antes de cada prueba (Ian)"],
], [2.2, 4.6, 2.2])
P("No se realizarán pruebas de funcionamiento mientras existan condiciones inseguras sin corregir. Antes de conectar el Dremel, el verificador (Ian) revisa que todos los puntos del registro estén en OK y firma la autorización de prueba.")

# ===================================================================
H1("8 Evidencias y anexos")
TBL(["ID", "Descripción y resultado demostrado", "Archivo o ubicación"], [
    ["E01", "Prototipo V2 armado (palanca con ranura, rodillos, soporte en perfil 2020).", "img/E01_prototipo.jpg"],
    ["E02", "Detalle de la ranura y del rodillo impreso de la V2: pared delgada y rodillo plástico.", "img/E02_ranura.jpg"],
    ["E03", "Ensamble C2 arriba y abajo (STEP con colores).", "Ensamble_C2_arriba.step / Ensamble_C2_abajo.step"],
    ["E04", "Vista explosionada C2.", "render/04_explosionado.png"],
    ["E05", "Corte del engrane y vistas laterales y frontal.", "render/05–08_*.png"],
    ["E06", "Revisión de interferencias en 3 posiciones (resultado: ninguna).", "check.py / interferencias.json"],
    ["E07", "Modelo paramétrico con todas las medidas como variables.", "prensa_c2.py"],
    ["E08", "STL por pieza en orientación de impresión (P01–P15).", "STL/*.stl"],
    ["E09", "BOM: piezas impresas, tornillería verificada, componentes, inventario contra compra y piezas retiradas.", "BOM_Prensa_Dremel_C2.xlsx"],
    ["E10", "Manual de armado detallado: orientación, identificación de piezas, 14 pasos con subpasos e imágenes etiquetadas.", "Manual_armado_V3.pdf"],
    ["E11", "Cálculo de la ranura V2 (acero y PLA) y matriz de 5 alternativas.", "Correcciones_Ranura_y_Mecanismos.pdf"],
    ["E12", "Fotos de las piezas impresas en PLA, del ensamble de la V3 y del registro de verificación firmado (05/11/2026).", "img/E12_*.jpg (se agregan en la entrega)"],
    ["E13", "Planos 2D de P01–P15 con tres vistas, cotas generales y tabla de cotas, tolerancias e interfaces críticas (15 hojas, incluye P16 y P17).", "Planos_V3_C2.pdf"],
    ["E14", "Barrido de interferencias en 7 posiciones de la carrera.", "sweep.py / interferencias_barrido.json"],
    ["A1–A5", "Anexos de cálculo: transmisión, resistencia, rigidez, resortes y esfuerzo admisible del PLA.", "Este documento y Memoria_calculo_V3_V4.pdf"],
], [0.9, 5.2, 2.9])
IMG2(R + "06_lateral_arriba.png", R + "07_lateral_abajo.png", 3.4, "Figura 5 (E05). Vista lateral arriba.", "Figura 6 (E05). Vista lateral abajo.")
IMG2(MED + "image3.jpg", MED + "image4.jpg", 3.4, "Figura 7 (E01). Prototipo V2 armado.", "Figura 8 (E02). Ranura y rodillo impreso de la V2.")

# ===================================================================
H1("9 Próxima entrega")
TBL(["Actividad y resultado esperado", "Responsable", "Fecha compromiso", "Recurso o dependencia"], [
    ["Recibir de robótica el eje hex y los 4 baleros; cortar el eje a 185 mm", "Manuel Harari López", "05/11/2026", "Equipo de robótica"],
    ["Imprimir P01–P15 en PLA (≈ 36 h, repartidas entre dos impresoras)", "Carlos Emiliano Escamilla Garibay y Manuel Harari López", "05/11/2026", "Impresoras Bambu, PLA"],
    ["Armar la V3 con eje y baleros hex y verificar cada paso con la lista del manual (medidas, escuadra, juego)", "Ian Carlo Olivares Chávez (verificación) y equipo", "05/11/2026", "Vernier, escuadra, llaves Allen, cautín, prensa"],
    ["Medir k de los resortes, elegir los agujeros de anclaje y cerrar la tabla del Anexo A4", "Carlos Emiliano Escamilla Garibay", "05/11/2026", "Vernier, botellas de 1 L"],
    ["Pruebas básicas de la V3 en la entrega: juego, carrera, retorno, probeta de insertos y resguardo", "Ian Carlo Olivares Chávez", "05/11/2026", "Lainas, vernier, pesas"],
    ["Pruebas completas de la V3: fuerza en la perilla, escuadra, empuje lateral y barrenado, con registro", "Equipo", "12/11/2026", "Dinamómetro, indicador, MDF"],
    ["V4 industrial: planos de fabricación de las piezas metálicas, BOM con procesos y cotización con fundidoras y talleres CNC", "Carlos Emiliano Escamilla Garibay y Manuel Harari López", "26/11/2026", "CAD V4, proveedores"],
    ["Avance 4: presentar la V4 industrial (CAD, cálculos en acero, costos) y los resultados de las pruebas de la V3", "Equipo", "26/11/2026", "Registro de pruebas V3"],
], [3.6, 2.1, 1.3, 2.0])
H2("Comparación contra el plan y recuperación")
TBL(["Hito del plan", "Plan original", "Real", "Desviación y acción de recuperación"], [
    ["Prototipo V2 funcional", "Avance 2", "Impreso y armado; no funcionó", "Se rediseñó el mecanismo (piñón–cremallera) en lugar de corregir la ranura."],
    ["Definición del mecanismo V3", "Avance 2", "Entregada en el avance 2", "Sin desviación."],
    ["CAD de detalle, planos y BOM", "Avance 3", "Completo (E03–E10, E13, E14)", "Sin desviación."],
    ["Compra de varilla Ø8 y 608ZZ", "Antes del avance 3", "No se consiguió a tiempo", "Se cambió a eje hex y baleros FRC prestados por robótica (sin costo, sin espera)."],
    ["Impresión y ensamble de la V3", "Avance 3", "En curso; se entrega el 05/11", "Impresión repartida en dos impresoras; ensamble guiado por el manual y verificado por Ian."],
    ["Pruebas funcionales completas", "Avance 3", "Básicas el 05/11; completas el 12/11", "Retraso de 1 semana por el cambio de mecanismo; se reportan en el avance 4."],
    ["Versión industrial", "Avance 4 (PA-GF)", "CAD, cálculos y costeo de la V4 en metal", "Se adelantó y se amplió: la V4 pasa de engranes en PA-GF a una máquina completa en metal."],
], [2.2, 1.5, 2.3, 3.0])
H2("Conclusiones técnicas y decisiones pendientes")
P("Conclusiones: la V3 (CAD C2) cierra todas las fallas de la V2. La transmisión por engrane trabaja dentro de sus límites (σ = 14.4 MPa con 150 N y un solo piñón; eje con n ≈ 5; balero más cargado con n₀ ≈ 4). Cada unión tiene tornillo, profundidad e inserto o tuerca definidos. Los resortes tienen anclajes ajustables y los topes están resueltos en los tres puntos. No hay interferencias en un barrido de 7 posiciones. Cada pieza tiene plano con sus cotas e interfaces críticas. El prototipo se puede fabricar con los recursos del equipo, sin compras y sin barrenar en el taller.")
P("Decisiones pendientes: (1) agujero inferior de cada resorte, según la k medida el 05/11; (2) confirmar la masa real del Dremel 8250 y del conjunto móvil con báscula; (3) cotizar la V4 con fundidoras y talleres de CNC para confirmar el costo estimado de ≈ $4,800 MXN por pieza.")

H1("10 Revisión antes de entregar")
P("☒ Datos y versión completos. ☒ Avance comparado con el plan (sección 9).")
P("☒ Cálculos con unidades y supuestos. ☒ Fichas DFM y DFA por componente.")
P("☒ Fichas de inyección de P06, P07, P13 y P14. ☒ CAD y planos identificados (E13).")
P("☒ Evidencia de fabricación y plan de pruebas (E12 se agrega en la entrega). ☒ Riesgos y controles documentados.")
P("☒ Próximas actividades con responsables y fechas. ☒ Fuentes y anexos incluidos.")

# ===================================================================
H1("Anexos")
H2("Anexo M · Matriz por componente")
TBL(["Código", "Función", "Material / proceso", "Justificación DFM", "Justificación DFA", "Inyección", "Estado / evidencia"], [
    ["P06 Piñón ×2", "Transmite el par a la cremallera", "PLA / FDM (V4: acero 1045 tallado)", "m 3, b 25 por Lewis; plano en la cama; sin soportes", "Hex sin opresor; 2 piezas iguales; fase por cara", "Aplica (ficha 5)", "CAD cerrado · E03, A2"],
    ["P07 Cremallera ×2", "Mueve el deslizador", "PLA / FDM (V4: acero 1045 tallado)", "De canto; capas fuera del pie del diente", "Ranuras ±2 mm para sincronizar; piezas iguales", "Aplica (ficha 5)", "CAD cerrado · E05, E13"],
    ["P01–P05 Cabezal, tapas, placa", "Soporte del eje, resguardo, carro", "PLA / FDM", "Partido en 2 para no usar soportes; insertos impresos", "Acceso Ø7 para la llave; tapa de servicio", "No aplica", "CAD cerrado · E03"],
    ["P08 Deslizador", "Riel, cremalleras, resortes, Dremel", "PLA / FDM", "Cara del riel en la cama", "Todo se atornilla en banco", "No aplica", "CAD cerrado"],
    ["P09–P11 Topes y socket", "Topes y fijación del perfil", "PLA / FDM", "Dedo de costado (plano de capa)", "Tope ajustable con una llave", "No aplica", "CAD cerrado"],
    ["P12–P15 Volante y accesorios", "Interfaz con el operador", "PLA / FDM (prod.: PA6-GF30)", "R60 cabe en la cama; sin soportes", "Volante izquierdo o derecho sin reimprimir", "Aplica P13 y P14 (ficha 5)", "CAD cerrado · E13"],
    ["C01–C02 Eje y baleros", "Torsión y apoyo", "Comerciales FRC", "Solo cortar y desbarbar", "Ceja como tope axial", "No aplica", "Por recibir · A2"],
    ["P16/P17 Montaje del Dremel 8250", "Sujeta y orienta el Dremel", "PLA / FDM", "Sin voladizos; rosca del 05 probada", "Orientación con un solo M4; mismos barrenos", "No aplica", "CAD cerrado · E13"],
    ["C03–C08 Comerciales", "Guía, columna, resortes, tornillería", "Comerciales / existentes", "Inventario; ≤ 20 mm", "3 llaves Allen", "No aplica", "Existentes · E09"],
], [1.3, 1.4, 1.3, 1.6, 1.6, 0.8, 1.0])

H2("Anexo A1 · Transmisión y torque")
P("Datos: m = 3 mm, z = 18 → d = m·z = 54 mm (r = 27 mm); volante R = 60 mm; carrera s = 60 mm. Dremel 8250: 590 g (ficha del fabricante); potencia no publicada, se toma 130 W como cota superior.")
P("Avance por vuelta = π·d = 169.6 mm, así que la carrera requiere 60/169.6 × 360° = 127° de giro. Ventaja mecánica = R/r = 60/27 = 2.22.")
P("Torque del husillo a 15 000 rpm: ω = 2π·15 000/60 = 1 571 rad/s; T = P/ω = 130/1 571 = 0.083 N·m (cota superior).")
P("Caso extremo: F = 150 N en la perilla → T = 150 × 0.060 = 9.0 N·m → Wt = T/r = 9 000/27 = 333 N; Wr = Wt·tan 20° = 121 N; W = 355 N. Uso normal: 30 N en la broca → 30/2.22 = 13.5 N en la mano.")
H2("Anexo A2 · Resistencia")
P("Lewis (Shigley, ec. 14-3), con Kv ≈ 1: σ = Wt/(b·m·Y) = 333/(25 × 3 × 0.309) = 14.4 MPa ≤ 15 MPa, aunque un solo piñón tome toda la carga; repartida entre los dos, ≈ 7.2 MPa. Cremallera (Y ≈ 0.485): σ = 9.2 MPa. Sin socavado porque z = 18 > 17.1.")
P("Juego: Δa = j/(2·tan α) = 0.25/(2 × 0.364) = 0.34 mm. En el CAD resultan 0.118 mm de holgura normal por flanco.")
P("DCL del eje (Figura A). Posiciones a lo largo del eje: centro del balero interior B1 en X 10.6, del balero de la tapa B3 en X 46.4 (L = 35.8 mm), centro del piñón en X 28.5 (a 17.9 mm de cada balero) y centro de la perilla en X 99 (a = 52.6 mm del balero B3). Caso extremo: F = 150 N en la perilla y un solo piñón cargado con W = 355 N.")
P("Reacciones por la perilla: R3 = F·(L + a)/L = 150 × 88.4/35.8 = 370 N; R1 = F·a/L = 150 × 52.6/35.8 = 220 N en sentido contrario. Por el piñón (centrado entre B1 y B3): W/2 = 178 N en cada uno. Sumando en el mismo sentido (conservador): R3 = 548 N y R1 = 220 + 178 = 398 N. Los baleros B2 y B4 del lado opuesto toman solo la carga de su piñón cuando este carga. Carga axial: los engranes rectos no producen; los collarines toman solo el empuje accidental de la mano (< 20 N).")
P("Eje hex de 1/2\" (diámetro inscrito de 12.7 mm; Al 6061-T6, Sy = 276 MPa, el caso más débil): τ = 16T/(πd³) = 16 × 9 000/(π × 12.7³) = 22.4 MPa. Momento en B3: M = F·a = 150 × 52.6 = 7.89 N·m → σ = 32M/(πd³) = 39.3 MPa. Von Mises: σ′ = √(39.3² + 3 × 22.4²) = 55 MPa → n = 276/55 = 5.0. Con 7075-T6 (Sy ≈ 500 MPa), n ≈ 9; con acero 1045, n ≥ 10. Un eje impreso de Ø8 llegaría a τ = 90 MPa (inviable).")
P("Baleros: el más cargado (B3) lleva 548 N contra C₀ = 2 220 N → n₀ ≈ 4.1 (estático, porque gira a < 1 rpm). Presión en el alojamiento de PLA: 548/(28.58 × 6.35) = 3.0 MPa, contra ≈ 50 MPa de compresión del PLA.")
P("Dedo de tope: 300 N con brazo de 62 mm → M = 18.6 N·m; sección de 16 × 30 → σ = 7.8 MPa, contra ≈ 50 MPa del PLA. Rayos del volante (16 × 10, PLA): 150 N a 40 mm → σ = 14.1 MPa (n ≈ 3.5). Rayo inyectado en U (paredes de 3 mm y nervadura de 1.8): I ≈ 2 830 mm⁴, W ≈ 354 mm³ → σ = 16.9 MPa contra ≈ 110 MPa del PA6-GF30 (n ≈ 6.5).")
H2("Anexo A3 · Rigidez de la columna, riel y volteo")
P("Columna 2020 (6063-T5, E = 69 GPa, I ≈ 7 000 mm⁴, W ≈ 700 mm³), con brazo eje Dremel–centro del perfil de 115 mm. Con 50 N: M = 5.75 N·m → σ = 8.2 MPa; giro a 170 mm θ = M·L/(E·I) = 0.002 rad (0.12°). Con 300 N: σ = 49 MPa → n ≈ 3.")
P("Riel MGN9H: momentos estáticos de catálogo (HIWIN, MGN09H): M₀X = 19.6, M₀Y = 18.6 y M₀Z = 18.6 N·m; C₀ = 4 020 N. Con 300 N en la broca a ≈ 55 mm del carro, M_P ≈ 16.5 N·m → n₀ = 18.6/16.5 = 1.13. Este caso ya es el máximo físico, porque la mano no puede dar más de ≈ 150 N en la perilla (333 N en la broca). En uso normal (30–50 N en la broca) el momento es de 2–3 N·m → n₀ ≈ 6–9. Los rieles genéricos pueden tener menos capacidad que el HIWIN, por eso se mantiene la advertencia en el manual.")
P("Volteo: la base se fija al banco con 2 prensas C; sin fijar, una fuerza lateral de 20 N a 300 mm de altura casi iguala el momento estabilizador.")
H2("Anexo A4 · Resortes de retorno")
P("Peso móvil: Dremel 8250 590 g + deslizador 192 g + cremalleras 52 g + dedo 27 g + riel ≈ 76 g + abrazadera P16 y buje P17 35 g ≈ 972 g = 9.5 N. Con ≈ 1 N de fricción, el objetivo es F(arriba) ≥ 12 N en total (6 N por lado).")
P("Medición de k: medir el largo libre L0; colgar 1 L de agua (9.81 N) y medir L1; colgar 2 L y medir L2. k = 9.81/(L2 − L1) N/mm; Fi = 9.81 − k·(L1 − L0).")
P("L_home es la distancia entre el perno superior y el inferior con el deslizador arriba; los agujeros permiten de 35 a 85 mm (perno superior fijo en Z 210). Con el perno superior fijo cabe 1 resorte por lado (L0 = 51 mm, Fi ≈ 1 N supuesto): F_arriba = 2·[Fi + k·(L_home − L0)]; F_abajo = F_arriba + 2·k·60; fuerza en la perilla debida a los resortes = F_abajo·r/R. Criterios: F_arriba ≥ 12 N y mano abajo ≤ 25 N.")
TBL(["k (N/mm)", "Resortes por lado", "L_home para 12 N (mm)", "F arriba (N)", "F abajo (N)", "Mano abajo (N)"], [
    ["0.3 (supuesto)", "1 × 7×51", "68", "12.0", "48.0", "21.6"],
    ["0.5 (supuesto)", "1 × 7×51", "61", "12.0", "72.0", "32.4"],
], [1.4, 1.6, 2.0, 1.3, 1.3, 1.4])
P("Con k = 0.5 la mano abajo pasa de 25 N: en ese caso se usa un resorte más suave del kit. Los valores de k son ilustrativos y la tabla se rehace con la k medida; L_home debe quedar entre 35 y 85 mm.", italic=True, size=9)
H2("Anexo A5 · Esfuerzo admisible del PLA impreso y anisotropía")
P("Resistencia a tensión del PLA impreso en FDM: ≈ 45–55 MPa en el plano de capa y ≈ 20–30 MPa entre capas (valores típicos de fichas técnicas de filamento y de ensayos publicados). A fatiga, el PLA impreso cae a ≈ 30–35 % de su resistencia a 10⁶ ciclos, es decir, ≈ 15 MPa en el plano de capa. Por eso se toma σ_adm = 15 MPa para carga repetida, con el esfuerzo siempre en el plano de capa.")
P("Anisotropía: P06 se imprime plano (eje del piñón vertical), así que el perfil del diente y su raíz quedan en el plano de capa. P07 se imprime de canto con el perfil del diente en el plano XY; la flexión del diente también queda en el plano de capa. En ninguno de los dos el esfuerzo de flexión del diente cruza las capas. El dedo P09 y los rayos del volante se orientan con el mismo criterio. El cabezal trabaja a compresión en los alojamientos (3 MPa), lejos del límite entre capas.")

d.save(OUT)
print("ok", OUT)
