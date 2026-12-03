import sys, itertools, json, os, math
sys.path.insert(0, os.path.dirname(__file__))
import cadquery as cq
import prensa_c2 as pc

fixed, moving, Lrk = pc.build()
print("Y_S %.2f  Z_RK0 %.2f  Lrack %.1f" % (pc.Y_S, pc.Z_RK0, Lrk))
def vol(a, b):
    try:
        r = a.intersect(b)
        return sum(s.Volume() for s in r.solids().vals())
    except Exception as e:
        return -1
# pares de contacto intencional (ajuste a presión / apoyo) se ignoran
ok_pairs = {("balero", "eje_hex"), ("separador", "eje_hex"), ("pinon", "eje_hex"), ("collarin", "eje_hex"), ("volante", "eje_hex"),
            ("balero", "cabezal"), ("balero", "tapa_lat"), ("perilla_", "volante"), ("pinon", "cremallera"),
            ("REF_carro", "placa_carro"), ("REF_riel", "REF_carro"), ("REF_perfil", "bloque_tope"), ("REF_perfil", "socket")}
def ok(a, b):
    for p, q in ok_pairs:
        if (a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)):
            return True
    return False
res = {}
fk = list(fixed)
# fijas entre sí
for a, b in itertools.combinations(fk, 2):
    if ok(a, b): continue
    bb1, bb2 = fixed[a].val().BoundingBox(), fixed[b].val().BoundingBox()
    if bb1.xmax < bb2.xmin or bb2.xmax < bb1.xmin or bb1.ymax < bb2.ymin or bb2.ymax < bb1.ymin or bb1.zmax < bb2.zmin or bb2.zmax < bb1.zmin: continue
    v = vol(fixed[a], fixed[b])
    if v > 0.5: print("FIJA", a, b, round(v, 1))
for name, dz in (("arriba", 0), ("media", pc.STROKE / 2), ("abajo", pc.STROKE)):
    mv = moving(dz) if False else None
    mv = pc.build()[1](dz) if False else None
for name, dz in (("arriba", 0), ("media", pc.STROKE / 2), ("abajo", pc.STROKE)):
    mv = moving(dz)
    hits = []
    for (a, A), (b, Bp) in itertools.product(mv.items(), fixed.items()):
        if ok(a, b): continue
        bb1, bb2 = A.val().BoundingBox(), Bp.val().BoundingBox()
        if bb1.xmax < bb2.xmin or bb2.xmax < bb1.xmin or bb1.ymax < bb2.ymin or bb2.ymax < bb1.ymin or bb1.zmax < bb2.zmin or bb2.zmax < bb1.zmin: continue
        v = vol(A, Bp)
        if v > 0.5: hits.append((a, b, round(v, 1)))
    rot = [k for k in mv if k.startswith(("pinon","eje","collarin","volante","perilla_","separador"))]
    sl = [k for k in mv if k not in rot]
    for a in rot:
        for b in sl:
            v = vol(mv[a], mv[b])
            if v > 0.5: hits.append((a, b, round(v, 1)))
    print(name, "interferencias:", hits if hits else "ninguna")
    res[name] = hits
json.dump(res, open(os.path.join(os.path.dirname(__file__), "interferencias.json"), "w"), indent=1)
