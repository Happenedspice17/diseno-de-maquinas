"""
Prensa para Dremel 3000 — mecanismo C2: doble piñón/cremallera, eje hex 1/2".
Origen: eje del Dremel sobre la cara superior de la base. X a la derecha del usuario,
Y hacia la columna (atrás), Z arriba. Unidades: mm. Posición "arriba" (home) = dz 0.

Uso:  python prensa_c2.py <carpeta_salida>
Genera STL por pieza (orientación de impresión), STEP del ensamble (arriba, media, abajo)
y reporta interferencias.
"""
import cadquery as cq, math, os, sys, itertools, json

# ======================= PARÁMETROS =======================
# --- holguras FDM
H_TOR = 0.3          # barreno para tornillo: nominal + 0.3
H_CB = 0.5           # caja (cabeza / tuerca) + 0.5
D_INS = 4.1          # barreno para inserto térmico M3
L_INS = 5.7          # largo del inserto M3
H_HEX = 0.3          # holgura del barreno hex 1/2"
# --- engrane (Shigley/Lewis): m3 z18 20° b25
M, Z, ALPHA, B = 3.0, 18, 20.0, 25.0
JB = 0.25            # juego entre dientes objetivo (>=0.2)
RP = M * Z / 2       # radio de paso 27
DA = JB / (2 * math.tan(math.radians(ALPHA)))   # aumento de distancia entre centros 0.34
P = math.pi * M      # paso circular 9.42
N_RACK = 11          # dientes de la cremallera
# --- eje hex 1/2" y balero hex bridado (REV-21-1915 / am-2986 / WCP)
HEX = 12.7
BRG_OD, BRG_W, FL_OD, FL_T = 28.58, 7.94, 31.12, 1.59
BRG_SEAT = BRG_OD - 0.05            # alojamiento a presión
SHAFT_L = 185.0
# --- cadena en Y
Y_SF = 29.0          # cara frontal del deslizador (Dremel r25 + 4)
T_SL = 16.0          # espesor del deslizador
Y_SB = Y_SF + T_SL   # 45 cara trasera (riel)
RAIL_W, RAIL_H, RAIL_L, RAIL_P = 9.0, 6.5, 200.0, 20.0     # MGN9
CAR_W, CAR_L, CAR_H = 20.0, 39.9, 10.0                     # MGN9H (H total)
CAR_B, CAR_C = 15.0, 16.0                                  # patrón M3
Y_CT = Y_SB + CAR_H  # 55 cara del carro
T_CP = 8.0           # placa del carro
Y_HF = Y_CT + T_CP   # 63 frente del cabezal
Y_PL = 58.0          # línea de paso de la cremallera
Y_S = Y_PL + RP + DA # 85.34 eje
Y_PF = 105.0         # cara frontal del perfil (se recorre 10 mm atrás)
PROF = 20.0
Y_HB = 127.0         # trasera del cabezal
# --- cadena en X
X_CB = 13.0          # mitad del bloque central
X_P0 = X_CB + FL_T + 1.41   # 16.0 cara interior del piñón
X_P1 = X_P0 + B             # 41.0
BOSS = (X_CB + FL_T, X_P1 + 1.41)  # 14.59 ... 42.41 contacto con anillos internos
X_SP = BOSS[1] + FL_T       # 44.0 cara interior de tapa lateral
T_SP = 10.0                 # tapa lateral
X_SPO = X_SP + T_SP         # 54
# --- cadena en Z
ZS = 200.0           # eje
Z_HB, Z_HT = ZS - 70, ZS + 70      # cabezal 130..270
Z_PK = (ZS - 35, ZS + 35)          # bolsa del piñón
STROKE = 60.0
Z_SL0, Z_SL1 = 90.0, 300.0         # deslizador
Z_RAIL0 = 98.0
Z_RK0 = ZS + P / 2 - 2 * P - P / 2 - 3.0    # base cremallera
Z_FING = (100.0, 130.0)            # dedo de tope (arriba toca el cabezal en Z 130)
# --- volante
R_W = 60.0
X_W0 = X_SPO + 0.5 + 10 + 0.5      # 65 cubo del volante
# --- resortes
X_SPR, Y_SPR = 49.0, 37.0
Z_PIN_UP = [210]                # un solo perno arriba (posición más baja)
Z_PIN_LO = [125, 130, 135, 140, 145, 150, 155, 160, 165, 170, 175]
# --- Dremel 3000 (envolvente)
DREMEL_D, Z_NOSE, Z_DTOP = 50.0, 70.0, 285.0
Z_STOP = 50.0       # base del bloque de tope (ejemplo: profundidad = Z_FING0 - (Z_STOP+12) = 38 mm)

# ======================= UTILIDADES =======================
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
def cyl(axis, c, d, a0, a1):
    """cilindro de diámetro d a lo largo de 'x','y','z' entre a0..a1, centro c=(u,v)"""
    if axis == 'x':
        return cq.Workplane("YZ").workplane(offset=a0).center(*c).circle(d / 2).extrude(a1 - a0)
    if axis == 'y':
        w = cq.Workplane("XZ").workplane(offset=-a0).center(*c).circle(d / 2).extrude(-(a1 - a0))
        return w
    return cq.Workplane("XY").workplane(offset=a0).center(*c).circle(d / 2).extrude(a1 - a0)
def hexX(c, af, a0, a1):
    return cq.Workplane("YZ").workplane(offset=a0).center(*c).polygon(6, af / math.cos(math.pi / 6)).extrude(a1 - a0)
def mirX(w):
    return w.mirror("YZ")

# ======================= ENGRANES =======================
def inv(a): return math.tan(a) - a
def gear_pts(m, z, alpha_deg, npt=10):
    a = math.radians(alpha_deg); r = m * z / 2; rb = r * math.cos(a)
    ra, rf = r + m, r - 1.25 * m
    psi_p = math.pi / (2 * z)
    pts = []
    for i in range(z):
        th = math.pi + 2 * math.pi * i / z           # diente apuntando a -Y
        r0 = max(rb, rf)
        flank = []
        for k in range(npt + 1):
            R = r0 + (ra - r0) * k / npt
            aR = math.acos(min(1, rb / R))
            psi = psi_p + inv(a) - inv(aR)
            flank.append((R, psi))
        right = [(R * math.cos(th - p), R * math.sin(th - p)) for R, p in flank]
        left = [(R * math.cos(th + p), R * math.sin(th + p)) for R, p in reversed(flank)]
        psi_root = flank[0][1]
        pts += [(rf * math.cos(th - psi_root), rf * math.sin(th - psi_root))] + right + left + \
               [(rf * math.cos(th + psi_root), rf * math.sin(th + psi_root))]
    return pts

def pinion():
    """piñón en coordenadas locales: eje X, centro (0,0,0), cara X 0..B, con bujes 1.41 a cada lado"""
    pts = gear_pts(M, Z, ALPHA)
    g = cq.Workplane("YZ").polyline(pts).close().extrude(B)
    g = g.cut(cq.Workplane("YZ").workplane(offset=-2).polygon(6, (HEX + H_HEX) / math.cos(math.pi / 6)).extrude(B + 4))
    # marca de fase en un diente (punto) — solo referencia visual
    g = g.cut(cq.Workplane("YZ").workplane(offset=B - 0.6).center(-(RP - 4), 0).circle(1).extrude(1))
    return g

T_SEP = 1.2
def separador(x0):
    """arandela separadora hex (piñón–anillo interior del balero)"""
    s = cyl('x', (Y_S, ZS), 18, x0, x0 + T_SEP)
    return s.cut(hexX((Y_S, ZS), HEX + H_HEX, x0 - 1, x0 + T_SEP + 1))

def rack():
    """cremallera local: X 0..B, base Y 0..(Y_PL-1.25m-Y_SB), dientes hacia +Y; Z 0..L"""
    yb = 0.0; yr = Y_PL - 1.25 * M - Y_SB; yp = Y_PL - Y_SB; yt = yp + M
    L = N_RACK * P + 8.0
    ta = math.tan(math.radians(ALPHA))
    h_root, h_tip = P / 4 + 1.25 * M * ta, P / 4 - M * ta
    # centros de dientes: espacio centrado en ZS en posición home
    z_off = ZS - Z_RK0
    centers = [z_off + P / 2 + k * P for k in range(-2, N_RACK - 2)]
    pts = [(yb, 0), (yb, L)]
    pts.append((yr, L))
    for zc in reversed(centers):
        pts += [(yr, zc + h_root), (yt, zc + h_tip), (yt, zc - h_tip), (yr, zc - h_root)]
    pts.append((yr, 0))
    w = cq.Workplane("YZ").polyline(pts).close().extrude(B)
    # 4 insertos M3 desde la cara trasera (Y=0)
    for zz in RACK_BOLTS_LOCAL():
        w = w.cut(cq.Workplane("XZ").workplane(offset=0).center(B / 2, zz).circle(D_INS / 2).extrude(-8))
    return w, L

def RACK_BOLTS_LOCAL():
    return [12.0, 37.0, 70.0, 95.0]

# ======================= PIEZAS =======================
def cabezal_der():
    """mitad derecha del cabezal (X 0..44). La izquierda es su espejo."""
    h = box(0, X_SP, Y_HF, Y_HB, Z_HB, Z_HT)
    h = h.cut(box(X_CB, X_SP + 1, Y_HF - 1, 119, *Z_PK))                       # bolsa del piñón
    h = h.cut(box(-1, 10.2, Y_PF, Y_HB + 1, Z_HB - 1, Z_HT + 1))               # perfil 2020
    h = h.cut(cyl('x', (Y_S, ZS), BRG_SEAT, X_CB - (BRG_W - FL_T), X_CB + 0.1))  # balero interior
    h = h.cut(cyl('x', (Y_S, ZS), 16.5, -1, X_CB))                             # paso del eje
    for zz in (Z_HB + 17.5, Z_HT - 17.5):
        # T-nut frontal (M5x12): caja Ø10 desde el frente, barreno Ø5.3 últimos 6 mm
        h = h.cut(cyl('y', (0, zz), 10, Y_HF - 1, Y_PF - 6))
        h = h.cut(cyl('y', (0, zz), 5 + H_TOR, Y_PF - 6.5, Y_PF + 1))
        # T-nut lateral (M5x12): barreno en la quijada X 10.2..16.2, canal Ø10 hasta X 44
        h = h.cut(cyl('x', (115, zz), 5 + H_TOR, 9, 16.2))
        h = h.cut(cyl('x', (115, zz), 10, 16.2, X_SP + 1))
    # unión de mitades: M3x20, cabeza en X=+8 (canal Ø6.5 desde X 44); tuerca en la otra mitad
    for yy in (72, 98):
        for zz, side in ((Z_HB + 7, -1), (Z_HT - 7, 1)):
            h = h.cut(cyl('x', (yy, zz), 3 + H_TOR, -1, 8))
            h = h.cut(cyl('x', (yy, zz), 6.5, 8, X_SP + 1))
    # insertos para la placa del carro (frente Y 63)
    for zz in (168, 232):
        h = h.cut(cyl('y', (X_EAR, zz), D_INS, Y_HF - 0.1, Y_HF + 9))
    # insertos para tapa lateral (cara X 44)
    for yy, zz in SP_BOLTS:
        h = h.cut(cyl('x', (yy, zz), D_INS, X_SP - 10, X_SP + 0.1))
    return h

X_EAR = 9.0         # tornillos placa carro -> cabezal (acceso con llave por barrenos Ø7 del deslizador)
SP_BOLTS = [(84, 145), (122, 136), (84, 255), (122, 264)]

def cabezal_izq():
    """espejo con alojamientos para tuercas de unión (ranura abierta abajo/arriba)"""
    h = mirX(cabezal_der())
    for yy in (72, 98):
        for zz, sgn in ((Z_HB + 7, -1), (Z_HT - 7, 1)):
            # tapar el canal de cabeza en la izquierda y abrir ranura para tuerca M3
            h = h.union(box(-X_SP + 0.5, -8.0, yy - 3.3, yy + 3.3, zz - 3.3, zz + 3.3))
            h = h.cut(cyl('x', (yy, zz), 3 + H_TOR, -X_SP, 1))
            z0, z1 = (Z_HB - 1, zz + 3.0) if sgn < 0 else (zz - 3.0, Z_HT + 1)
            h = h.cut(box(-10.4 - 0.2, -8.0 + 0.0, yy - 2.9, yy + 2.9, z0, z1))
    return h

def tapa_lateral():
    """tapa lateral derecha X 44..54 con balero exterior y horquilla superior de resortes"""
    t = box(X_SP, X_SPO, Y_HF, Y_HB, Z_HB, Z_HT)
    t = t.cut(cyl('x', (Y_S, ZS), BRG_SEAT, X_SP - 0.1, X_SP + (BRG_W - FL_T)))
    t = t.cut(cyl('x', (Y_S, ZS), 16.5, X_SP, X_SPO + 1))
    for zz in (Z_HB + 17.5, Z_HT - 17.5):
        t = t.cut(cyl('x', (115, zz), 10, X_SP - 1, X_SPO + 1))
    for yy in (72, 98):
        for zz in (Z_HB + 7, Z_HT - 7):
            t = t.cut(cyl('x', (yy, zz), 6.5, X_SP - 1, X_SPO + 1))
    for yy, zz in SP_BOLTS:
        t = t.cut(cyl('x', (yy, zz), 3 + H_TOR, X_SP - 1, X_SPO + 1))
        t = t.cut(cyl('x', (yy, zz), 5.5 + H_CB, X_SPO - 3, X_SPO + 1))
    # horquilla superior maciza (sin ranura): tuerca M3 en la cara interior, M3x12 desde el realce exterior
    f = box(X_SP, X_SPO, Y_SF, Y_HF, 192, 268)   # 18 mm de material bajo el perno
    t = t.union(f)
    for zz in Z_PIN_UP:
        t = t.union(cyl('x', (Y_SPR, zz), 10, X_SPO - 0.1, X_SPO + 2))                  # realce exterior: total 12 mm para M3x12 del kit
        t = t.cut(cyl('x', (Y_SPR, zz), 3 + H_TOR, X_SP - 1, X_SPO + 3))                 # M3x12 de afuera hacia adentro
        t = t.cut(cq.Workplane("YZ").workplane(offset=X_SP - 0.1).center(Y_SPR, zz)
                  .polygon(6, (5.5 + 0.3) / math.cos(math.pi / 6)).extrude(2.6 + 0.1))   # tuerca M3 en la cara interior
    return t

def placa_carro():
    p = box(-13.8, 13.8, Y_CT, Y_HF, ZS - 40, ZS + 40)
    for sx in (1, -1):
        for sz in (1, -1):
            x, zz = sx * CAR_B / 2, ZS + sz * CAR_C / 2
            p = p.cut(cyl('y', (x, zz), 3 + H_TOR, Y_CT - 1, Y_HF + 1))
            p = p.cut(cyl('y', (x, zz), 5.5 + H_CB, Y_HF - 3, Y_HF + 1))     # caja trasera (M3x8)
        for zz in (168, 232):
            p = p.cut(cyl('y', (sx * X_EAR, zz), 3 + H_TOR, Y_CT - 1, Y_HF + 1))
            p = p.cut(cyl('y', (sx * X_EAR, zz), 5.5 + H_CB, Y_CT - 1, Y_CT + 3.2))  # caja frontal (M3x12)
    return p

def deslizador():
    s = box(-43, 43, Y_SF, Y_SB, Z_SL0, Z_SL1)
    s = s.union(box(-30, 30, 22, Y_SF + 0.1, Z_SL0, 110))                       # bloque del montaje
    # montaje Dremel (pieza 05 conservada): 2x M5x20 desde abajo, tuerca en ranura frontal
    for sx in (1, -1):
        s = s.cut(cyl('z', (sx * 18, 32), 5 + H_TOR, Z_SL0 - 1, 101))
        s = s.cut(box(sx * 18 - 4.15, sx * 18 + 4.15, 21, 36.2, 95, 99.3))
    # insertos del riel MGN9 (10 x M3x8) en la cara trasera
    for k in range(10):
        zz = Z_RAIL0 + 10 + k * RAIL_P
        s = s.cut(cyl('y', (0, zz), D_INS, Y_SB - 8, Y_SB + 0.1))
    # acceso de llave Allen a los tornillos placa-carro -> cabezal (en posición arriba)
    for sx in (1, -1):
        for zz in (168, 232):
            s = s.cut(cyl('y', (sx * X_EAR, zz), 7, Y_SF - 1, Y_SB + 1))
    # cremalleras: 4 ranuras M3 (±2 mm) por lado con caja frontal
    for sx in (1, -1):
        xc = sx * (X_P0 + B / 2)
        for zl in RACK_BOLTS_LOCAL():
            zz = Z_RK0 + zl
            s = s.cut(cq.Workplane("XZ").workplane(offset=-(Y_SF - 1)).center(xc, zz).slot2D(4 + 3 + H_TOR, 3 + H_TOR, 90).extrude(-(T_SL + 2)))
            s = s.cut(cq.Workplane("XZ").workplane(offset=-(Y_SF - 1)).center(xc, zz).slot2D(4 + 5.5 + H_CB, 5.5 + H_CB, 90).extrude(-4))
        # dedo de tope: 3 x M4x20 con caja frontal Ø7.5 x 6
    for zz in (120, 145, 170):
        s = s.cut(cyl('y', (22, zz), 4 + H_TOR, Y_SF - 1, Y_SB + 1))
        s = s.cut(cyl('y', (22, zz), 7 + H_CB, Y_SF - 1, Y_SF + 6))
    # horquillas inferiores de resortes
    for sx in (1, -1):
        f = box(*sorted((sx * 42, sx * 54)), Y_SF, Y_SB, 120, 180).cut(box(*sorted((sx * 47, sx * 51)), Y_SF - 1, Y_SB + 1, 119, 181))
        s = s.union(f)
        for zz in Z_PIN_LO:
            s = s.cut(cyl('x', (Y_SPR, zz), 3 + H_TOR, *sorted((sx * 41, sx * 55))))
    return s

def dedo():
    d = box(14, 30, Y_SB, 55, 92, 175).union(box(14, 30, 55, 117, *Z_FING))
    for zz in (120, 145, 170):
        d = d.cut(cyl('y', (22, zz), 4 + H_TOR, Y_SB - 1, 56))
        d = d.cut(box(22 - 3.65 - 0.2, 31, 50, 53.3, zz - 3.65 - 0.2, zz + 3.65 + 0.2))   # ranura tuerca M4
    return d

def socket():
    s = box(-35, 35, 75, 135, 0, 40)
    s = s.cut(box(-10.15, 10.15, Y_PF - 0.15, Y_PF + PROF + 0.15, 5, 41))
    for x in (-28, 28):
        for y in (81, 129):
            s = s.cut(cyl('z', (x, y), 4.6, -1, 6))
    for sx in (1, -1):
        s = s.cut(cyl('x', (115, 22.5), 5 + H_TOR, *sorted((sx * 9, sx * 20.15))))   # M5x16: 10 de pared
        s = s.cut(cyl('x', (115, 22.5), 10, *sorted((sx * 20.15, sx * 36))))
    return s

def bloque_tope():
    """tope de profundidad: se fija en la ranura lateral derecha del perfil con M5x16 + T-nut"""
    b = box(10, 32, Y_PF, Y_PF + PROF, 0, 12)
    b = b.cut(cyl('x', (Y_PF + 10, 6), 5 + H_TOR, 9, 20.2))     # M5x16: 10 de pared
    b = b.cut(cyl('x', (Y_PF + 10, 6), 10, 20.2, 33))
    return b

# ---- montaje del Dremel 8250: abrazadera P16 + buje roscado giratorio P17 (orientación libre)
Z_MT = 80.0                       # cara inferior del montaje (igual que el montaje 05 anterior)
D_BUJE, D_NECK = 34.0, 28.4       # buje: cuerpo y cuello
Z_BJ0, Z_BJC, Z_BJN, Z_BJ1 = 10.5, 26.9, 29.7, 30.5   # buje (local): base, inicio de cono, fin de cono, tope
def montaje_8250():
    """P16: abrazadera partida. Ceja trasera con 2 M5x20 al deslizador (mismos barrenos X±18, Y32);
    anillo Ø44 con barreno Ø34.4 y labio cónico arriba (tope del buje contra el empuje); orejas con M4x20 + tuerca."""
    m = box(-25, 25, 8, 40, Z_MT, Z_MT + 10)
    m = m.union(cyl('z', (0, 0), 44, Z_MT, Z_MT + 29.5))
    m = m.union(box(-7.5, 7.5, -31, -17, Z_MT, Z_MT + 29.5))
    m = m.cut(cyl('z', (0, 0), D_BUJE + 0.4, Z_MT - 1, Z_MT + 26.8))
    cone = cq.Workplane("XY").workplane(offset=Z_MT + 26.79).circle((D_BUJE + 0.4) / 2).workplane(offset=2.72).circle(14.5).loft()
    m = m.cut(cone).cut(cyl('z', (0, 0), 29.0, Z_MT + 29.0, Z_MT + 31))
    m = m.cut(box(-1, 1, -32, -15, Z_MT - 1, Z_MT + 31))                      # ranura de apriete
    zb = Z_MT + 14.75
    m = m.cut(cyl('x', (-25, zb), 4 + H_TOR, -9, 9))                          # M4x20
    m = m.cut(cq.Workplane("YZ").workplane(offset=-9).center(-25, zb).polygon(6, (7 + 0.3) / math.cos(math.pi / 6)).extrude(9 - 4.3))  # tuerca M4
    for sx in (1, -1):
        m = m.cut(cyl('z', (sx * 18, 32), 5 + H_TOR, Z_MT - 1, Z_MT + 11))     # M5x20 al deslizador
    return m

def buje_solido():
    """P17 simplificado para el CAD (la rosca 3/4"-12 real va en el STL)."""
    pts = [(8.6, Z_BJ0), (D_BUJE / 2, Z_BJ0), (D_BUJE / 2, Z_BJC), (D_NECK / 2, Z_BJN), (D_NECK / 2, Z_BJ1), (8.6, Z_BJ1)]
    b = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return b.translate((0, 0, Z_MT))

def dremel_8250():
    """envolvente del Dremel 8250: 244 x 54 x 47 mm; hombro sobre el buje (Z_MT+30.5)"""
    z0 = Z_MT + Z_BJ1
    body = box(-27, 27, -23.5, 23.5, z0, z0 + 225).edges("|Z").fillet(12)
    nose = cyl('z', (0, 0), 18, Z_MT + 10, z0 + 0.1)
    collet = cyl('z', (0, 0), 12, Z_MT - 18, Z_MT + 10.1)
    return body.union(nose).union(collet)

def collarin(x0):
    c = cyl('x', (Y_S, ZS), 30, x0, x0 + 10)
    c = c.cut(hexX((Y_S, ZS), HEX + H_HEX, x0 - 1, x0 + 11))
    # prisionero radial M3x8 sobre una cara plana del hex (hacia -Z), tuerca en ranura abierta atrás
    c = c.cut(cyl('z', (x0 + 5, Y_S), 3 + H_TOR, ZS - 16, ZS))
    c = c.cut(cyl('z', (x0 + 5, Y_S), 5.5 + H_CB, ZS - 16, ZS - 12))
    c = c.cut(box(x0 + 5 - 2.9, x0 + 5 + 2.9, Y_S - 2.9, Y_S + 20, ZS - 10.7, ZS - 8.2))
    return c

def volante():
    x0 = X_W0
    w = cyl('x', (Y_S, ZS), 40, x0, x0 + 16)
    angs = [150, 270, 30]
    for a in angs:
        ar = math.radians(a)
        yy, zz = Y_S + R_W * math.cos(ar), ZS + R_W * math.sin(ar)
        sp = cq.Workplane("YZ").workplane(offset=x0 + 6).center(Y_S, ZS).rect(R_W, 16, centered=(False, True)).extrude(10)
        sp = sp.rotate((0, Y_S, ZS), (1, Y_S, ZS), a)
        w = w.union(sp).union(cyl('x', (yy, zz), 22, x0 + 6, x0 + 16))
    w = w.cut(hexX((Y_S, ZS), HEX + H_HEX, x0 - 1, x0 + 17))
    for a in angs:
        ar = math.radians(a)
        yy, zz = Y_S + R_W * math.cos(ar), ZS + R_W * math.sin(ar)
        w = w.cut(cyl('x', (yy, zz), 5 + H_TOR, x0 + 5, x0 + 17))
        w = w.cut(cq.Workplane("YZ").workplane(offset=x0 + 5).center(yy, zz).polygon(6, (8 + 0.3) / math.cos(math.pi / 6)).extrude(5.5))
    return w, angs

def perilla(yy, zz):
    x0 = X_W0 + 16
    k = cyl('x', (yy, zz), 24, x0, x0 + 36).edges(">X").fillet(4)
    k = k.cut(cyl('x', (yy, zz), 5 + H_TOR, x0 - 1, x0 + 7))
    k = k.cut(cyl('x', (yy, zz), 9.5, x0 + 6, x0 + 37))
    return k

def eje():
    return hexX((Y_S, ZS), HEX, -SHAFT_L / 2, SHAFT_L / 2)

def balero(x_face, inward):
    """balero hex bridado; x_face = cara con ceja; inward=+1 si el cuerpo va hacia +X"""
    if inward > 0:
        a0, a1 = x_face, x_face + BRG_W
        fl = (x_face - 0, x_face + FL_T)
    else:
        a0, a1 = x_face - BRG_W, x_face
        fl = (x_face - FL_T, x_face)
    b = cyl('x', (Y_S, ZS), BRG_OD, a0, a1).union(cyl('x', (Y_S, ZS), FL_OD, *fl))
    return b.cut(hexX((Y_S, ZS), HEX, a0 - 1, a1 + 1))

# ======================= ENSAMBLE =======================
def build():
    P_ = {}
    P_["cabezal_der"] = cabezal_der()
    P_["cabezal_izq"] = cabezal_izq()
    tl = tapa_lateral()
    P_["tapa_lat_der"] = tl
    P_["tapa_lat_izq"] = mirX(tl)
    P_["placa_carro"] = placa_carro()
    R_ = {}
    pin = pinion()
    R_["pinon_der"] = pin.translate((X_P0, Y_S, ZS))
    R_["pinon_izq"] = pin.translate((-X_P1, Y_S, ZS))
    R_["eje_hex"] = eje()
    R_["separador_1"] = separador(BOSS[0] + 0.05)
    R_["separador_2"] = separador(X_P1 + 0.05)
    R_["separador_3"] = mirX(separador(BOSS[0] + 0.05))
    R_["separador_4"] = mirX(separador(X_P1 + 0.05))
    R_["collarin_der"] = collarin(X_SPO + 0.5)
    R_["collarin_izq"] = mirX(collarin(X_SPO + 0.5))
    R_["collarin_ext"] = collarin(X_W0 + 16 + 0.5)
    vw, angs = volante()
    R_["volante"] = vw
    for i, a in enumerate(angs):
        ar = math.radians(a)
        R_[f"perilla_{i+1}"] = perilla(Y_S + R_W * math.cos(ar), ZS + R_W * math.sin(ar))
    P_["socket"] = socket()
    P_["bloque_tope"] = bloque_tope().translate((0, 0, Z_STOP))
    # balero inner (ceja en X 13 hacia afuera, cuerpo hacia el centro) y outer (ceja en X 44 hacia adentro)
    P_["balero_1"] = balero(X_CB + FL_T, -1)
    P_["balero_2"] = mirX(balero(X_CB + FL_T, -1))
    P_["balero_3"] = balero(X_SP - FL_T, +1)
    P_["balero_4"] = mirX(balero(X_SP - FL_T, +1))
    # fijas de referencia
    P_["REF_perfil_2020"] = box(-10, 10, Y_PF, Y_PF + PROF, 0, 295)
    P_["REF_carro_MGN9H"] = box(-CAR_W / 2, CAR_W / 2, Y_SB + 1.5, Y_CT, ZS - CAR_L / 2, ZS + CAR_L / 2)
    fixed = P_
    rk, Lrk = rack()
    def moving(dz):
        Mv = {}
        Mv["deslizador"] = deslizador()
        Mv["dedo_tope"] = dedo()
        Mv["cremallera_der"] = rk.translate((X_P0, Y_SB, Z_RK0))
        Mv["cremallera_izq"] = rk.translate((-X_P1, Y_SB, Z_RK0))
        Mv["REF_riel_MGN9"] = box(-RAIL_W / 2, RAIL_W / 2, Y_SB, Y_SB + RAIL_H, Z_RAIL0, Z_RAIL0 + RAIL_L)
        Mv["montaje_8250"] = montaje_8250()
        Mv["buje_roscado"] = buje_solido()
        Mv["REF_dremel_8250"] = dremel_8250()
        out = {k: v.translate((0, 0, -dz)) for k, v in Mv.items()}
        ang = math.degrees(dz / RP)
        for k, v in R_.items():
            out[k] = v.rotate((0, Y_S, ZS), (1, Y_S, ZS), ang)
        return out
    return fixed, moving, Lrk

REF_STEP = "/home/claude/stl_in/Ensamble_referencia.step"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    fixed, moving, Lrk = build()
    print("Y_S", round(Y_S, 2), "Z_RK0", round(Z_RK0, 2), "L_rack", round(Lrk, 1))
