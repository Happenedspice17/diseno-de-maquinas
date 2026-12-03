import itertools, json, sys
import prensa_v4 as v
OK = [("carro", "cabezal"), ("carro", "riel"), ("balero", "cabezal"), ("balero", "eje"), ("pinon", "eje"), ("pinon", "cremallera"),
      ("columna", "base"), ("columna", "cabezal"), ("columna", "anillo"), ("eje", "volante"), ("volante", "perillas"), ("eje", "resorte"),
      ("caja", "resorte"), ("buje", "deslizador"), ("REF_dremel", "buje"), ("varilla", "deslizador"), ("tuercas", "varilla"),
      ("cremallera", "deslizador"), ("riel", "deslizador"), ("tuercas", "cabezal"), ("caja", "cabezal")]
def ok(a, b): return any((a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)) for p, q in OK)
def vol(a, b):
    try: return sum(s.Volume() for s in a.intersect(b).solids().vals())
    except Exception: return -1
f, mv = v.build()
res = {}
for dz in range(0, 61, 10):
    allp = dict(f); allp.update(mv(dz)); hits = []
    for (a, A), (b, Bp) in itertools.combinations(allp.items(), 2):
        if ok(a, b): continue
        b1, b2 = A.val().BoundingBox(), Bp.val().BoundingBox()
        if b1.xmax < b2.xmin or b2.xmax < b1.xmin or b1.ymax < b2.ymin or b2.ymax < b1.ymin or b1.zmax < b2.zmin or b2.zmax < b1.zmin: continue
        vv = vol(A, Bp)
        if vv > 0.5: hits.append((a, b, round(vv, 1)))
    print(dz, hits or "ninguna", flush=True); res[dz] = hits
# engrane: holgura pinon-cremallera
json.dump({str(k): v for k, v in res.items()}, open("interferencias_v4.json", "w"), indent=1)
