"""
P18 - Adaptador de cautín para la prensa (reemplaza a la P16 + Dremel).
Sujeta el MANGO del cautín (no el barril caliente) en una abrazadera partida; la ceja inferior
se atornilla al deslizador con los mismos 2 x M5x20 (X±18, Y32) que la P16.
Ejes del ensamble V3: X derecha, Y hacia la columna, Z arriba. Eje del cautín = Z en (0,0), punta hacia abajo.
Uso: python cautin.py <D_mango> <salida.stl>
"""
import math, sys, os
import cadquery as cq

H_TOR = 0.3
D_MANGO = float(sys.argv[1]) if len(sys.argv) > 1 else 21.0   # diámetro medido del mango
CLEAR = 0.2                       # holgura radial total del barreno
D_LIP = 17.5                      # barreno del tope inferior (deja pasar nuez/barril, apoya el mango)
L_BARRIL = 95.0                   # del fondo del mango a la punta (supuesto)
STROKE = 60.0
Z_MT = 80.0                       # cara inferior de la ceja (igual que P16)
Z_LIP = STROKE + L_BARRIL + 8.0   # fondo del tope: punta a 8 mm de la mesa con el deslizador abajo
H_RING = 40.0
T_LIP = 3.0
WALL = 7.0

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
def cyl(axis, c, d, a0, a1):
    if axis == 'x':
        return cq.Workplane("YZ").workplane(offset=a0).center(*c).circle(d / 2).extrude(a1 - a0)
    return cq.Workplane("XY").workplane(offset=a0).center(*c).circle(d / 2).extrude(a1 - a0)

def adaptador(d_mango=D_MANGO):
    db = d_mango + CLEAR
    R = db / 2 + WALL
    z0, z1 = Z_LIP, Z_LIP + H_RING
    # anillo con base cónica a 45° (se imprime sin soportes): R_lip+3.5 -> R en 45°
    r_bot = D_LIP / 2 + 3.5
    h_cone = R - r_bot
    prof = [(0, z0), (r_bot, z0), (R, z0 + h_cone), (R, z1), (0, z1)]
    ring = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    # ceja inferior igual a la P16 (50 x 32 x 10)
    flange = box(-25, 25, 8, 40, Z_MT, Z_MT + 10)
    # costilla vertical delante del bloque del deslizador (Y 11..21; el bloque empieza en Y 22)
    rib = box(-11, 11, 11, 20, Z_MT + 10 - 0.1, z1 - 4)
    # puente entre costilla y anillo (llena el hueco Y 17..21 hasta el cilindro)
    rib2 = box(-11, 11, 11, 20, z0, z1)
    m = flange.union(rib).union(rib2).union(ring)
    # oreja de apriete (-Y) con chaflán inferior de 45°
    yo0, yo1 = -(R + 9), -(R - 5)
    ear_prof = [(yo1, z0), (yo1, z1), (yo0, z1), (yo0, z0 + (yo1 - yo0))]
    ear = cq.Workplane("YZ").workplane(offset=-7.5).polyline(ear_prof).close().extrude(15)
    m = m.union(ear)
    # barrenos: mango, tope inferior
    m = m.cut(cyl('z', (0, 0), db, z0 + T_LIP, z1 + 1))
    m = m.cut(cyl('z', (0, 0), D_LIP, z0 - 1, z0 + T_LIP + 0.1))
    # ranura de apriete
    m = m.cut(box(-0.75, 0.75, yo0 - 1, -(db / 2 - 2), z0 - 1, z1 + 1))
    # M4x20 con tuerca atrapada en -X
    zb, yb = (z0 + z1) / 2, (yo0 + yo1) / 2
    m = m.cut(cyl('x', (yb, zb), 4 + H_TOR, -9, 9))
    m = m.cut(cq.Workplane("YZ").workplane(offset=-9).center(yb, zb).polygon(6, (7 + 0.3) / math.cos(math.pi / 6)).extrude(9 - 4.3))
    # 2 x M5x20 al deslizador
    for sx in (1, -1):
        m = m.cut(cyl('z', (sx * 18, 32), 5 + H_TOR, Z_MT - 1, Z_MT + 11))
    return m

if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else "adaptador_cautin.stl"
    m = adaptador()
    cq.exporters.export(m, out, exportType="STL", tolerance=0.02, angularTolerance=0.1)
    print("ok", out)
