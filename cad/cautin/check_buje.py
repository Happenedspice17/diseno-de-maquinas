import sys
sys.path.insert(0, '/home/claude/prensa'); sys.path.insert(0, '/home/claude/prensa/cautin')
import cadquery as cq, trimesh
import prensa_c2 as pc, buje_cautin as bc
t = trimesh.load('buje_cautin_D21.stl')
print('watertight', t.is_watertight, 'cuerpos', len(t.split(only_watertight=False)), 'vol cm3', round(t.volume/1000, 1), 'bounds', t.bounds.round(2).tolist())
n, a, c = t.face_normals, t.area_faces, t.triangles_center
print('voladizo >46° (mm2):', round(a[(n[:, 2] < -0.72) & (c[:, 2] > bc.Z_MT + bc.Z_BJ0 + 0.2)].sum(), 1))
part = bc.buje(21.0)
fixed, moving, _ = pc.build()
def vol(x, y):
    try:
        r = x.intersect(y); return sum(s.Volume() for s in r.solids().vals())
    except Exception: return -1
def bbo(p, q):
    p, q = p.val().BoundingBox(), q.val().BoundingBox()
    return not (p.xmax < q.xmin or q.xmax < p.xmin or p.ymax < q.ymin or q.ymax < p.ymin or p.zmax < q.zmin or q.zmax < p.zmin)
skip = ("buje_roscado", "REF_dremel_8250")
for z in range(0, 61, 10):
    mv = moving(float(z)); p = part.translate((0, 0, -z)); hits = []
    for k, v in list(fixed.items()) + ([(k, v) for k, v in mv.items() if k not in skip] if z == 0 else []):
        if bbo(p, v):
            x = vol(p, v)
            if x > 0.01: hits.append((k, round(x, 2)))
    print('dz=%02d' % z, hits or 'sin interferencia')
# mango y barril (supuestos) dentro del buje
zl = bc.Z_MT + bc.Z_LIP
mango = cq.Workplane("XY").workplane(offset=zl + bc.T_LIP).circle(21.0 / 2).extrude(200)
barril = cq.Workplane("XY").workplane(offset=zl - 150).circle(14 / 2).extrude(150 + bc.T_LIP + 0.5)
print('mango Ø21 vs buje (mm3, apriete esperado):', round(vol(part, mango), 1))
print('nuez/barril Ø14 vs buje:', round(vol(part, barril), 2))
print('holgura radial barril->tubo Ø22: %.1f mm, ->tope Ø17.5: %.2f mm' % ((22 - 14) / 2, (17.5 - 14) / 2))
print('punta en casa Z = %.0f, con deslizador abajo Z = %.0f' % (zl - bc.L_BARRIL, zl - bc.L_BARRIL - 60))
