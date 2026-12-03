import os, math, cadquery as cq
import prensa_v4 as v
OUT = "/home/claude/prensa/v4/out"; R = "/home/claude/prensa/v4/_r"
os.makedirs(OUT, exist_ok=True)
COL = {"base": (0.29, 0.31, 0.34), "columna": (0.80, 0.82, 0.85), "cabezal": (0.90, 0.36, 0.07), "carro": (0.15, 0.16, 0.18),
       "balero": (0.7, 0.7, 0.72), "caja": (0.12, 0.12, 0.13), "anillo": (0.12, 0.12, 0.13), "deslizador": (0.72, 0.75, 0.78),
       "riel": (0.25, 0.26, 0.28), "buje": (0.80, 0.65, 0.28), "cremallera": (0.55, 0.57, 0.60), "pinon": (0.55, 0.57, 0.60),
       "eje": (0.45, 0.47, 0.5), "volante": (0.82, 0.84, 0.87), "perillas": (0.08, 0.08, 0.08), "resorte": (0.2, 0.2, 0.2),
       "varilla": (0.75, 0.77, 0.8), "tuercas": (0.75, 0.77, 0.8), "REF": (0.85, 0.85, 0.85)}
def col(k):
    for p, c in COL.items():
        if k.startswith(p): return cq.Color(*c)
f, mv = v.build()
for name, dz in (("arriba", 0), ("abajo", v.STROKE)):
    parts = dict(f); parts.update(mv(dz))
    asm = cq.Assembly(name=f"Prensa_Dremel_V4_{name}")
    os.makedirs(f"{R}/{name}", exist_ok=True)
    for k, w in parts.items():
        asm.add(w, name=k, color=col(k))
        cq.exporters.export(w, f"{R}/{name}/{k}.stl", tolerance=0.08, angularTolerance=0.2)
    asm.export(f"{OUT}/Ensamble_V4_{name}.step")
EXP = {"base": (0, 0, -90), "columna": (0, 60, -40), "anillo_columna": (0, 60, -20), "cabezal": (0, 70, 60), "carro_MGN12H": (0, 30, 60),
       "balero_der": (110, 70, 60), "balero_izq": (-110, 70, 60), "caja_resorte": (-150, 70, 60), "resorte_espiral": (-125, 70, 60),
       "eje": (40, 70, 60), "pinon_der": (75, 70, 60), "pinon_izq": (-75, 70, 60), "volante": (150, 70, 60), "perillas": (180, 70, 60),
       "deslizador": (0, -60, 0), "riel_MGN12": (0, -20, 0), "cremallera_der": (30, -20, 0), "cremallera_izq": (-30, -20, 0),
       "buje_laton": (0, -100, -60), "REF_dremel_8250": (0, -170, 30), "varilla_tope": (-70, -60, 40), "tuercas_tope": (-70, -60, 80)}
parts = dict(f); parts.update(mv(0))
os.makedirs(f"{R}/exp", exist_ok=True)
for k, w in parts.items():
    cq.exporters.export(w.translate(EXP.get(k, (0, 0, 0))), f"{R}/exp/{k}.stl", tolerance=0.1, angularTolerance=0.25)
print("ok")
