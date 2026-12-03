import sys, os, json
sys.path.insert(0, '/home/claude/prensa')
import cadquery as cq
import prensa_c2 as pc
import cautin as cz

part = cz.adaptador(21.0)
fixed, moving, _ = pc.build()
def vol(a, b):
    try:
        r = a.intersect(b); return sum(s.Volume() for s in r.solids().vals())
    except Exception as e:
        return -1
def bbo(a, b):
    p, q = a.val().BoundingBox(), b.val().BoundingBox()
    return not (p.xmax < q.xmin or q.xmax < p.xmin or p.ymax < q.ymin or q.ymax < p.ymin or p.zmax < q.zmin or q.zmax < p.zmin)
skip = ("montaje_8250", "buje_roscado", "REF_dremel_8250")
res = {}
for z in range(0, 61, 10):
    dz = float(z)
    mv = moving(dz)
    p = part.translate((0, 0, -dz))
    hits = []
    for k, v in fixed.items():
        if bbo(p, v):
            x = vol(p, v)
            if x > 0.5: hits.append((k, round(x, 1)))
    if z == 0:
        for k, v in mv.items():
            if k in skip: continue
            if bbo(p, v):
                x = vol(p, v)
                if x > 0.01: hits.append((k, round(x, 1)))
    print("dz=%02d" % z, hits if hits else "sin interferencia")
    res[z] = hits
# holgura mínima al resto con el deslizador arriba y abajo (distancia)
for z in (0, 60):
    p = part.translate((0, 0, -z)); mv = moving(float(z))
    dmin = {}
    for k, v in list(fixed.items()) + [(k, v) for k, v in mv.items() if k not in skip]:
        if not bbo(p, v):
            # distancia aproximada por bbox
            a, b = p.val().BoundingBox(), v.val().BoundingBox()
            d = max(a.xmin - b.xmax, b.xmin - a.xmax, a.ymin - b.ymax, b.ymin - a.ymax, a.zmin - b.zmax, b.zmin - a.zmax)
            dmin[k] = round(d, 1)
    near = sorted(dmin.items(), key=lambda t: t[1])[:4]
    print("dz=%02d más cercanos (bbox):" % z, near)
json.dump({str(k): v for k, v in res.items()}, open("interferencias_cautin.json", "w"), indent=1)
