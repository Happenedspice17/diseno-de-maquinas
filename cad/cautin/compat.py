import sys
sys.path.insert(0,'/home/claude/prensa'); sys.path.insert(0,'/home/claude/prensa/cautin')
import cadquery as cq, prensa_c2 as pc, buje_cautin as bc
BORE, LIP, PASO = 21.0-bc.APRIETE, bc.D_LIP, bc.D_PASO
ZL = bc.Z_MT + bc.Z_LIP          # 140: fondo del mango
fixed, moving, _ = pc.build()
buje = bc.buje(21.0)
def vol(a,b):
    try: return sum(s.Volume() for s in a.intersect(b).solids().vals())
    except Exception: return -1
def cautin(Dm, Hm, Dn, Ln, Db, L, z0):
    m = cq.Workplane("XY").workplane(offset=z0+bc.T_LIP).circle(Dm/2).extrude(Hm)
    n = cq.Workplane("XY").workplane(offset=z0+bc.T_LIP-Ln).circle(Dn/2).extrude(Ln+0.01)
    b = cq.Workplane("XY").workplane(offset=z0+bc.T_LIP-L).circle(Db/2).extrude(L-Ln+0.01)
    return m.union(n).union(b)
# (nombre, Ø mango, largo mango, Ø nuez, largo nuez, Ø barril, mango->punta)
P = [("Chino 908S 60-80W", 21.0, 145, 13.0, 15, 7.0, 95),
     ("Steren lápiz 30-40W", 19.0, 120, 11.0, 10, 6.0, 80),
     ("Steren 60W", 22.0, 150, 14.0, 15, 8.0, 100),
     ("Mango grueso 25 mm", 25.0, 150, 16.0, 15, 9.0, 110)]
for nom, Dm, Hm, Dn, Ln, Db, L in P:
    g = Dm - BORE
    if g > 0.4: mango = "NO ENTRA (%.1f mm más grueso)" % g
    elif g >= 0: mango = "entra justo (%.1f de apriete)" % g
    elif g >= -1.0: mango = "entra, se aprieta con el M3 (%.1f de juego)" % -g
    else: mango = "FLOJO (%.1f de juego, más que el M3)" % -g
    nuez = "pasa (%.2f mm de aire)" % ((LIP-Dn)/2) if Dn <= LIP-0.5 else "NO PASA el tope Ø%.1f" % LIP
    zt = ZL - L
    c = cautin(min(Dm, BORE-0.01), Hm, Dn, Ln, Db, L, ZL)
    hits = []
    for z in range(0, 61, 10):
        cc, mv = c.translate((0,0,-z)), moving(float(z))
        for k, v in list(fixed.items()) + [(k, v) for k, v in mv.items() if k not in ("buje_roscado","REF_dremel_8250")] + [("buje_cautin", buje.translate((0,0,-z)))]:
            x = vol(cc, v)
            if x > 0.05: hits.append((z, k, round(x,1)))
    print("\n%s | mango: %s | nuez: %s" % (nom, mango, nuez))
    print("  punta arriba Z=%.0f, abajo Z=%.0f %s | choques: %s" % (zt, zt-60, "(usar tope)" if zt-60 < 0 else "", hits or "ninguno"))
