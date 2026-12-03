"""
P17-C: buje para cautín. Sustituye solo al buje roscado P17; entra en la abrazadera P16 igual que el original
(cuerpo Ø34, cono y cuello Ø28.4 que asienta en el labio de la P16) y sigue hacia arriba como tubo, donde agarra el mango.
Así la punta queda alta. Coordenadas locales como la P17 (z desde la cara inferior de la P16).
Uso: python buje_cautin.py <D_mango> <salida.stl>
"""
import sys, math
import cadquery as cq

D_MANGO = float(sys.argv[1]) if len(sys.argv) > 1 else 21.0
APRIETE = -0.2                # barreno = mango + 0.2 -> Ø21.2 (entra libre; lo fijan los 3 opresores)
D_BUJE, D_NECK = 34.0, 28.4
Z_BJ0, Z_BJC, Z_BJN = 10.5, 26.9, 29.7
Z_MT = 80.0
L_BARRIL = 95.0               # fondo del mango -> punta (supuesto)
Z_LIP = 45.0                  # local: fondo del mango (apoya en el tope)
T_LIP = 3.0
D_LIP = 17.5                  # deja pasar la nuez y el barril, apoya el mango
D_PASO = 22.0                 # tubo inferior: aire alrededor del barril caliente
H_AGARRE = 40.0
Z_TOP = Z_LIP + T_LIP + H_AGARRE
# opresores M5 radiales en la zona de agarre: barreno Ø4.2 para machuelo M5
N_OPR, D_TAP, ANG_OPR = 3, 4.4, (270, 30, 150)   # 270 = frente (-Y); ninguno apunta al deslizador (+Y)

def buje(d_mango=D_MANGO):
    db = d_mango - APRIETE
    out = [(0, Z_BJ0), (D_BUJE / 2, Z_BJ0), (D_BUJE / 2, Z_BJC), (D_NECK / 2, Z_BJN), (D_NECK / 2, Z_TOP), (0, Z_TOP)]
    b = cq.Workplane("XZ").polyline(out).close().revolve(360, (0, 0, 0), (0, 1, 0))
    # barreno interior: paso Ø22 -> cono 45° -> tope Ø17.5 -> agarre
    r_p, r_l, r_g = D_PASO / 2, D_LIP / 2, db / 2
    inn = [(0, Z_BJ0 - 1), (r_p, Z_BJ0 - 1), (r_p, Z_LIP - (r_p - r_l)), (r_l, Z_LIP), (r_l, Z_LIP + T_LIP),
           (r_g, Z_LIP + T_LIP), (r_g, Z_TOP + 1), (0, Z_TOP + 1)]
    b = b.cut(cq.Workplane("XZ").polyline(inn).close().revolve(360, (0, 0, 0), (0, 1, 0)))
    # 3 opresores M5 a 120°, a media altura del agarre
    zc = Z_LIP + T_LIP + 25.0   # 1 cm más arriba que antes; 15 mm bajo el borde superior
    for ang in ANG_OPR:
        h = cq.Workplane("YZ").workplane(offset=0).center(0, zc).circle(D_TAP / 2).extrude(D_NECK)
        b = b.cut(h.rotate((0, 0, 0), (0, 0, 1), ang))
    return b.translate((0, 0, Z_MT))

if __name__ == "__main__":
    out = sys.argv[2] if len(sys.argv) > 2 else "buje_cautin.stl"
    m = buje()
    cq.exporters.export(m, out, exportType="STL", tolerance=0.02, angularTolerance=0.1)
    print("ok", out, "punta en casa Z =", Z_MT + Z_LIP - L_BARRIL)
