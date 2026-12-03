"""Prensa para Dremel - V4 industrial (piezas metálicas: fundición, CNC, tallado).
Ejes: X derecha, Y hacia la columna, Z arriba; origen en el eje del Dremel sobre la mesa."""
import math
import cadquery as cq

# ---------------------------------------------------------------- parámetros
M, Z, B = 2.0, 18, 16.0          # engrane acero: módulo, dientes, ancho
RP = M * Z / 2                   # 18 mm
JB = 0.15                        # juego entre dientes
Y_SF, Y_SB = 28.0, 42.0          # deslizador: cara frontal / trasera
RAIL_H, CAR_H = 8.0, 13.0        # MGN12: alto del riel, alto total
Y_HF = Y_SB + CAR_H              # 55: cara frontal del cabezal (asiento del carro)
Y_PL = Y_SB + 15 - M             # 55: línea de paso de la cremallera
Y_S = Y_PL + RP + JB / (2 * math.tan(math.radians(20)))   # eje del piñón
Z_S = 200.0
X_P = 22.0                       # centro de cada piñón
COL_D, Y_C = 30.0, 120.0         # columna Ø30 en Y 120
STROKE = 60.0
Z_RAIL0, L_RAIL = 170.0, 120.0
Z_RK0, L_RK = 186.0, 88.0        # cremallera (casa)
X_BRG = 42.0                     # centro de baleros 6001 (±)
R_W = 60.0                       # radio del volante

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))
def cyl(ax, c, d, a0, a1):
    if ax == "z": return cq.Workplane("XY").workplane(offset=a0).center(*c).circle(d / 2).extrude(a1 - a0)
    if ax == "x": return cq.Workplane("YZ").workplane(offset=a0).center(*c).circle(d / 2).extrude(a1 - a0)
    if ax == "y": return cq.Workplane("XZ").workplane(offset=-a0).center(*c).circle(d / 2).extrude(-(a1 - a0))

# ----------------------------------------------------------- perfil de diente
def inv(a): return math.tan(a) - a
def gear_pts(m, z, alpha_deg=20, npt=10):
    a = math.radians(alpha_deg); r = m * z / 2; rb = r * math.cos(a)
    ra, rf = r + m, r - 1.25 * m
    psi_p = math.pi / (2 * z)
    pts = []
    for i in range(z):
        th = math.pi + 2 * math.pi * i / z
        r0 = max(rb, rf); flank = []
        for k in range(npt + 1):
            R = r0 + (ra - r0) * k / npt
            aR = math.acos(min(1, rb / R)); flank.append((R, psi_p + inv(a) - inv(aR)))
        right = [(R * math.cos(th - p), R * math.sin(th - p)) for R, p in flank]
        left = [(R * math.cos(th + p), R * math.sin(th + p)) for R, p in reversed(flank)]
        pr = flank[0][1]
        pts += [(rf * math.cos(th - pr), rf * math.sin(th - pr))] + right + left + [(rf * math.cos(th + pr), rf * math.sin(th + pr))]
    return pts

def involute_gear(m, z, b, bore=0.0):
    g = cq.Workplane("YZ").polyline(gear_pts(m, z)).close().extrude(b)
    if bore: g = g.cut(cq.Workplane("YZ").circle(bore / 2).extrude(b))
    return g

P = math.pi * M
def rack(m, n, b, h):
    """cremallera local: X 0..b, base Y 0, dientes hacia +Y (punta en h), Z 0..L; huecos centrados en Z_S (casa)"""
    yp = Y_PL - Y_SB; yr = yp - 1.25 * m; yt = yp + m
    L = L_RK; ta = math.tan(math.radians(20))
    h_root, h_tip = P / 4 + 1.25 * m * ta, P / 4 - m * ta
    z_off = Z_S - Z_RK0
    centers = [c for c in (z_off + P / 2 + k * P for k in range(-12, 14)) if 2 < c - h_root and c + h_root < L - 2]
    pts = [(0, 0), (0, L), (yr, L)]
    for zc in reversed(centers):
        pts += [(yr, zc + h_root), (yt, zc + h_tip), (yt, zc - h_tip), (yr, zc - h_root)]
    pts.append((yr, 0))
    return cq.Workplane("YZ").polyline(pts).close().extrude(b), L

# ================================================================= piezas
def base():
    """P1 hierro gris ASTM A48 Cl.30, fundición en arena; mesa fresada con 4 ranuras en T radiales."""
    W2, L0, L1, T = 120.0, -140.0, 150.0, 8.0
    b = box(-W2, W2, L0, L1, -T, 0).edges("|Z").fillet(14)
    skirt = box(-W2, W2, L0, L1, -36, -T).edges("|Z").fillet(14).cut(box(-W2 + 6, W2 - 6, L0 + 6, L1 - 6, -37, -T + 0.01).edges("|Z").fillet(8))
    b = b.union(skirt)
    for x in (-60, 0, 60):
        b = b.union(box(x - 2.5, x + 2.5, L0 + 5, L1 - 5, -30, -T))
    for y in (-70, 20):
        b = b.union(box(-W2 + 5, W2 - 5, y - 2.5, y + 2.5, -30, -T))
    boss = cyl("z", (0, Y_C), 60, -36, 40).union(box(-30, 30, Y_C - 5, L1, -36, 40))
    b = b.union(boss.edges(">Z").fillet(4))
    b = b.cut(cyl("z", (0, Y_C), COL_D + 0.02, -30, 50))
    for ang in (35, 145, 215, 325):
        r = math.radians(ang)
        s = cq.Workplane("XY").workplane(offset=-6).center(0, 0).slot2D(70, 8, 0).extrude(7)
        s2 = cq.Workplane("XY").workplane(offset=-T - 0.01).slot2D(70, 14, 0).extrude(T - 5)
        tslot = s.union(s2).translate((70, 0, 0)).rotate((0, 0, 0), (0, 0, 1), ang)
        b = b.cut(tslot)
    b = b.cut(cyl("z", (0, 0), 30, -50, 1))
    for sx in (1, -1):
        b = b.cut(cyl("x", (Y_C, 22), 8.5, sx * 20, sx * 40) if sx > 0 else cyl("x", (Y_C, 22), 8.5, -40, -20))
    return b

def columna():
    """P2 barra de acero 1045 Ø30 h8, cromo duro, rectificada."""
    return cyl("z", (0, Y_C), COL_D, -30, 360).edges(">Z").chamfer(1.5)

def cabezal():
    """P3 aluminio A356-T6 (fundición en molde permanente) maquinado: abraza la columna, aloja baleros 6001."""
    h0, h1 = 158.0, 242.0
    c = box(-50, 50, Y_HF, Y_S + 22, h0, h1).edges("|Y").fillet(10)
    c = c.union(box(-30, 30, Y_S, Y_C + 24, h0, h1).edges("|Z").fillet(8))
    c = c.union(cyl("z", (0, Y_C), COL_D + 18, h0, h1))
    c = c.union(box(-22, 22, Y_C + 14, Y_C + 30, h0 + 6, h1 - 6))          # orejas de apriete
    c = c.union(box(-56, -40, 28, Y_HF + 2, 232, 244).edges("|Z").fillet(4))  # oreja del tope
    c = c.cut(cyl("z", (0, Y_C), COL_D + 0.05, h0 - 1, h1 + 1))
    c = c.cut(box(-1.2, 1.2, Y_C, Y_C + 31, h0 - 1, h1 + 1))               # ranura de apriete
    c = c.cut(cyl("x", (Y_C + 22, 200), 8.4, -23, 23))                    # M8 de apriete
    for sx in (1, -1):
        x0, x1 = (X_P - B / 2 - 1.5, X_P + B / 2 + 1.5)
        if sx < 0: x0, x1 = -x1, -x0
        c = c.cut(box(x0, x1, Y_HF - 4, Y_S + 21, h0 - 1, h1 + 1))         # ranura de piñón y cremallera
        xs = 50 if sx > 0 else -50
        c = c.cut(cyl("x", (Y_S, Z_S), 28.0, min(xs, xs - sx * 8), max(xs, xs - sx * 8)))   # alojamiento 6001
    c = c.cut(cyl("x", (Y_S, Z_S), 17.0, -51, 51))
    for sx in (1, -1):
        for sz in (1, -1):
            c = c.cut(cyl("y", (sx * 10, Z_S + sz * 10), 2.5, Y_HF - 1, Y_HF + 8))   # M3 del carro (machuelo)
    c = c.cut(cyl("z", (-48, 35), 9, 230, 250))
    return c

def eje():
    """P4 acero 4140 bonificado Ø16/Ø12, cuñeros para piñones y volante."""
    e = cyl("x", (Y_S, Z_S), 12, -68, 72)
    e = e.union(cyl("x", (Y_S, Z_S), 16, -X_BRG + 4, X_BRG - 4))
    return e

def pinon(sx):
    g = involute_gear(M, Z, B, bore=16.0)
    g = g.cut(box(-1, B + 1, -2.5, 2.5, 6.0, 10.3))     # cuñero (arriba)
    g = g.translate((sx * X_P - B / 2, Y_S, Z_S))
    return g

def cremallera(sx, dz=0):
    w, L = rack(M, 14, B, 15.0)
    w = w.translate((sx * X_P - B / 2, Y_SB, Z_RK0 - dz))
    return w, L

def deslizador(dz=0):
    """P6 aluminio 6061-T6 CNC: lleva riel, cremalleras, abrazadera del Dremel integrada y oreja del tope."""
    d = box(-40, 40, Y_SF, Y_SB, 95, 292).edges("|Y").fillet(6)
    d = d.union(box(-30, 30, -6, Y_SF + 1, 80, 104))
    d = d.union(cyl("z", (0, 0), 48, 80, 104))
    d = d.union(box(-7, 7, -36, -18, 80, 104))
    d = d.union(box(-58, -40, Y_SF, Y_SB, 95, 108))                      # oreja del tope de profundidad
    d = d.cut(cyl("z", (0, 0), 34.4, 79, 105))
    d = d.cut(box(-1, 1, -37, -15, 79, 105))
    d = d.cut(cyl("x", (-28, 92), 5.5, -8, 8))
    d = d.cut(cyl("z", (-48, 35), 6.8, 94, 109))
    for z in range(int(Z_RAIL0) + 10, int(Z_RAIL0 + L_RAIL), 25):
        d = d.cut(cyl("y", (0, z), 2.5, Y_SB - 8, Y_SB + 1))
    for sx in (1, -1):
        for z in (Z_RK0 + 12, Z_RK0 + 44, Z_RK0 + 76):
            d = d.cut(cyl("y", (sx * X_P, z), 4.5, Y_SF - 1, Y_SB + 1))
    d = d.cut(box(-38, 38, Y_SF - 0.5, Y_SF + 2, 120, 280).edges("|Y").fillet(4))   # aligerado frontal
    return d.translate((0, 0, -dz))

def riel(dz=0):
    return box(-6, 6, Y_SB, Y_SB + RAIL_H, Z_RAIL0, Z_RAIL0 + L_RAIL).translate((0, 0, -dz))
def carro():
    return box(-13.5, 13.5, Y_SB + 3, Y_HF, Z_S - 22.7, Z_S + 22.7)

def buje(dz=0):
    """P8 latón CuZn39Pb3 torneado, rosca interior 3/4\"-12."""
    b = cyl("z", (0, 0), 34, 90, 106).cut(cyl("z", (0, 0), 17.4, 89, 107))
    b = b.union(cyl("z", (0, 0), 40, 104, 107).cut(cyl("z", (0, 0), 17.4, 103, 108)))
    return b.translate((0, 0, -dz))

def dremel(dz=0):
    z0 = 107.0
    body = box(-27, 27, -23.5, 23.5, z0, z0 + 225).edges("|Z").fillet(12)
    return body.union(cyl("z", (0, 0), 18, 92, z0 + 0.1)).union(cyl("z", (0, 0), 12, 66, 92.1)).translate((0, 0, -dz))

def volante(rot=0.0):
    """P9 Zamak 3 inyectado a presión, 3 rayos R60, cubo con cuñero; perillas DIN 39 comerciales."""
    x0 = 52.0
    v = cyl("x", (Y_S, Z_S), 34, x0, x0 + 18)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        sp = box(x0 + 4, x0 + 14, -5, 5, 0, R_W).rotate((0, 0, 0), (1, 0, 0), math.degrees(a) - 90).translate((0, Y_S, Z_S))
        v = v.union(sp)
        cy, cz = Y_S + R_W * math.cos(a), Z_S + R_W * math.sin(a)
        v = v.union(cyl("x", (cy, cz), 18, x0 + 2, x0 + 16))
    v = v.cut(cyl("x", (Y_S, Z_S), 12.02, x0 - 1, x0 + 19))
    return v.rotate((0, Y_S, Z_S), (1, Y_S, Z_S), rot)

def perillas(rot=0.0):
    out = None
    for k in range(3):
        a = math.radians(90 + 120 * k)
        cy, cz = Y_S + R_W * math.cos(a), Z_S + R_W * math.sin(a)
        p = cyl("x", (cy, cz), 22, 68, 100).edges(">X").fillet(6)
        out = p if out is None else out.union(p)
    return out.rotate((0, Y_S, Z_S), (1, Y_S, Z_S), rot)

def caja_resorte():
    """P10 caja del resorte espiral de retorno (acero embutido) en el lado izquierdo."""
    c = cyl("x", (Y_S, Z_S), 58, -72, -52).edges("<X").fillet(4)
    return c.cut(cyl("x", (Y_S, Z_S), 50, -70, -51.9))
def resorte_espiral():
    return cyl("x", (Y_S, Z_S), 48, -69, -57).cut(cyl("x", (Y_S, Z_S), 13, -70, -56))

def tope(dz=0):
    """P11 varilla M8 con escala grabada + 2 tuercas moleteadas."""
    r = cyl("z", (-48, 35), 8, 100, 330)
    t = cyl("z", (-48, 35), 18, 244 + STROKE, 252 + STROKE).union(cyl("z", (-48, 35), 18, 253 + STROKE, 261 + STROKE))
    return r.translate((0, 0, -dz)), t.translate((0, 0, -dz))

def anillo_seguridad():
    """anillo de tope de la columna (debajo del cabezal)."""
    return cyl("z", (0, Y_C), 46, 144, 156).cut(cyl("z", (0, Y_C), COL_D + 0.2, 143, 157))

def balero(sx):
    xs = X_BRG * sx
    return cyl("x", (Y_S, Z_S), 28, xs - 4, xs + 4).cut(cyl("x", (Y_S, Z_S), 12, xs - 5, xs + 5))

def build():
    fixed = {"base": base(), "columna": columna(), "cabezal": cabezal(), "carro_MGN12H": carro(),
             "balero_der": balero(1), "balero_izq": balero(-1), "caja_resorte": caja_resorte(), "anillo_columna": anillo_seguridad()}
    def moving(dz):
        rot = math.degrees(dz / RP)
        m = {}
        m["deslizador"] = deslizador(dz); m["riel_MGN12"] = riel(dz); m["buje_laton"] = buje(dz); m["REF_dremel_8250"] = dremel(dz)
        for sx, n in ((1, "der"), (-1, "izq")):
            m[f"cremallera_{n}"] = cremallera(sx, dz)[0]
            m[f"pinon_{n}"] = pinon(sx).rotate((0, Y_S, Z_S), (1, Y_S, Z_S), rot)
        m["eje"] = eje(); m["volante"] = volante(rot); m["perillas"] = perillas(rot); m["resorte_espiral"] = resorte_espiral()
        r, t = tope(dz); m["varilla_tope"] = r; m["tuercas_tope"] = t
        return m
    return fixed, moving
