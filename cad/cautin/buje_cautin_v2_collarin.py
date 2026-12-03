"""
P17-C: buje para cautín. Sustituye solo al buje roscado P17; entra en la abrazadera P16 igual que el original
(cuerpo Ø34, cono y cuello Ø28.4 que asienta en el labio de la P16) y sigue hacia arriba como tubo, donde agarra el mango.
Así la punta queda alta. Coordenadas locales como la P17 (z desde la cara inferior de la P16).
Uso: python buje_cautin.py <D_mango> <salida.stl>
"""
import sys, math
import cadquery as cq

D_MANGO = float(sys.argv[1]) if len(sys.argv) > 1 else 21.0
APRIETE = 0.8                 # barreno = mango - 0.8 -> Ø20.2 (1 mm más cerrado que el anterior)
D_BUJE, D_NECK = 34.0, 28.4
Z_BJ0, Z_BJC, Z_BJN = 10.5, 26.9, 29.7
Z_MT = 80.0
L_BARRIL = 95.0               # fondo del mango -> punta (supuesto)
Z_LIP = 45.0                  # local: fondo del mango (apoya en el tope)
T_LIP = 3.0
D_LIP = 17.5                  # deja pasar la nuez y el barril, apoya el mango
D_PASO = 22.0                 # tubo inferior: aire alrededor del barril caliente
H_AGARRE = 20.0
Z_TOP = Z_LIP + T_LIP + H_AGARRE
W_RAN, L_RAN = 1.6, 17.0      # ranuras de la pinza
# collarín de apriete (se pone por arriba, ya montado el buje)
H_COL, D_COL = 12.0, 42.0
H_TOR = 0.3

def collarin(d_mango=D_MANGO):
    z0 = Z_TOP - H_COL
    c = cq.Workplane("XY").workplane(offset=z0).circle(D_COL / 2).extrude(H_COL)
    # oreja (-Y) para M3x12 + tuerca
    c = c.union(cq.Workplane("XY").box(12, 12, H_COL).translate((0, -(D_COL / 2 + 4), z0 + H_COL / 2)))
    c = c.cut(cq.Workplane("XY").workplane(offset=z0 - 1).circle((D_NECK + 0.3) / 2).extrude(H_COL + 2))
    c = c.cut(cq.Workplane("XY").box(1.5, 20, H_COL + 2).translate((0, -(D_COL / 2 + 2), z0 + H_COL / 2)))
    yb, zb = -(D_COL / 2 + 4.5), z0 + H_COL / 2
    c = c.cut(cq.Workplane("YZ").workplane(offset=-7).center(yb, zb).circle((3 + H_TOR) / 2).extrude(14))
    c = c.cut(cq.Workplane("YZ").workplane(offset=-7).center(yb, zb).polygon(6, (5.5 + 0.3) / math.cos(math.pi / 6)).extrude(7 - 3.4))
    c = c.cut(cq.Workplane("YZ").workplane(offset=4).center(yb, zb).circle((5.5 + 0.5) / 2).extrude(4))
    return c.translate((0, 0, Z_MT))

def buje(d_mango=D_MANGO):
    db = d_mango - APRIETE
    out = [(0, Z_BJ0), (D_BUJE / 2, Z_BJ0), (D_BUJE / 2, Z_BJC), (D_NECK / 2, Z_BJN), (D_NECK / 2, Z_TOP), (0, Z_TOP)]
    b = cq.Workplane("XZ").polyline(out).close().revolve(360, (0, 0, 0), (0, 1, 0))
    # barreno interior: paso Ø22 -> cono 45° -> tope Ø17.5 -> agarre
    r_p, r_l, r_g = D_PASO / 2, D_LIP / 2, db / 2
    inn = [(0, Z_BJ0 - 1), (r_p, Z_BJ0 - 1), (r_p, Z_LIP - (r_p - r_l)), (r_l, Z_LIP), (r_l, Z_LIP + T_LIP),
           (r_g, Z_LIP + T_LIP), (r_g, Z_TOP + 1), (0, Z_TOP + 1)]
    b = b.cut(cq.Workplane("XZ").polyline(inn).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    # pinza: 4 ranuras axiales en la zona de agarre (el collarín las cierra sobre el mango)
    for ang in (45, 135, 225, 315):
        sl = cq.Workplane("XY").box(D_NECK, W_RAN, L_RAN + 1).translate((D_NECK / 2, 0, Z_TOP - L_RAN / 2 + 0.5))
        b = b.cut(sl.rotate((0, 0, 0), (0, 0, 1), ang))
    return b.translate((0, 0, Z_MT))

if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else "buje_cautin.stl"
    m = buje()
    cq.exporters.export(m, out, exportType="STL", tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(collarin(), out.replace(".stl", "_collarin.stl"), exportType="STL", tolerance=0.02, angularTolerance=0.1)
    print("ok", out, "punta en casa Z =", Z_MT + Z_LIP - L_BARRIL)
