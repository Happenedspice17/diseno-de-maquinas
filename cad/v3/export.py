import sys, os, math, json
sys.path.insert(0, os.path.dirname(__file__))
import cadquery as cq
import prensa_c2 as pc

OUT = sys.argv[1]
os.makedirs(f"{OUT}/STL", exist_ok=True); os.makedirs(f"{OUT}/render", exist_ok=True)
fixed, moving, Lrk = pc.build()

def springs(dz):
    out = None
    for sx in (1, -1):
        s = pc.cyl('z', (sx * pc.X_SPR, pc.Y_SPR), 7.0, 150 - dz, 210)
        out = s if out is None else out.union(s)
    return out

# ---- STL en orientación de impresión
PRINT = {  # nombre: (pieza, rotación (eje, grados), material, cantidad)
 "P01_cabezal_derecho": ("cabezal_der", ((0, 1, 0), -90)),
 "P02_cabezal_izquierdo": ("cabezal_izq", ((0, 1, 0), 90)),
 "P03_tapa_lateral_derecha": ("tapa_lat_der", ((0, 1, 0), -90)),      # cara interior sobre la cama
 "P04_tapa_lateral_izquierda": ("tapa_lat_izq", ((0, 1, 0), 90)),
 "P05_placa_carro": ("placa_carro", ((1, 0, 0), 90)),
 "P06_pinon_m3z18_x2": ("pinon_der", ((0, 1, 0), -90)),
 "P07_cremallera_m3_x2": ("cremallera_der", ((0, 1, 0), -90)),
 "P08_deslizador": ("deslizador", ((1, 0, 0), -90)),
 "P09_dedo_tope": ("dedo_tope", ((0, 1, 0), -90)),
 "P10_socket_perfil": ("socket", None),
 "P11_bloque_tope": ("bloque_tope", ((0, 1, 0), -90)),
 "P12_collarin_x3": ("collarin_der", ((0, 1, 0), -90)),
 "P13_volante": ("volante", ((0, 1, 0), 90)),
 "P14_perilla_x3": ("perilla_1", ((0, 1, 0), -90)),
 "P15_separador_x4": ("separador_1", ((0, 1, 0), -90)),
 "P16_montaje_8250": ("montaje_8250", None),
}
mv0 = moving(0)
allp = dict(fixed); allp.update(mv0)
info = {}
for fn, (k, rot) in PRINT.items():
    w = allp[k]
    if rot: w = w.rotate((0, 0, 0), rot[0], rot[1])
    bb = w.val().BoundingBox()
    w = w.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
    bb = w.val().BoundingBox()
    cq.exporters.export(w, f"{OUT}/STL/{fn}.stl", tolerance=0.03, angularTolerance=0.1)
    info[fn] = dict(size=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)], vol_cm3=round(w.val().Volume() / 1000, 1))
    print(fn, info[fn])
json.dump(info, open(f"{OUT}/piezas_info.json", "w"), indent=1)

# ---- STEP del ensamble (arriba) con colores
COL = {"cabezal": (0.36, 0.48, 0.60), "tapa_lat": (0.30, 0.42, 0.55), "placa_carro": (0.45, 0.55, 0.68),
       "pinon": (0.18, 0.62, 0.36), "cremallera": (0.88, 0.35, 0.16), "deslizador": (0.78, 0.45, 0.23),
       "dedo": (0.70, 0.40, 0.20), "eje": (0.25, 0.25, 0.3), "collarin": (0.6, 0.6, 0.6), "volante": (0.79, 0.64, 0.15),
       "perilla": (0.15, 0.15, 0.15), "separador": (0.2, 0.5, 0.3), "socket": (0.45, 0.6, 0.5), "bloque": (0.95, 0.77, 0.26), "balero": (0.75, 0.75, 0.78), "montaje": (0.45, 0.62, 0.72), "buje": (0.85, 0.85, 0.3),
       "REF": (0.55, 0.55, 0.55)}
def col(k):
    for p, c in COL.items():
        if k.startswith(p): return cq.Color(*c)
    return cq.Color(0.6, 0.6, 0.6)
for name, dz in (("arriba", 0), ("abajo", pc.STROKE)):
    asm = cq.Assembly(name=f"Prensa_Dremel_C2_{name}")
    parts = dict(fixed); parts.update(moving(dz))
    if dz > 0: parts.pop("bloque_tope")
    parts["REF_resortes"] = springs(dz)
    for k, w in parts.items():
        asm.add(w, name=k, color=col(k))
    asm.export(f"{OUT}/Ensamble_C2_{name}.step")
    # STLs para render
    os.makedirs(f"{OUT}/_r/{name}", exist_ok=True)
    for k, w in parts.items():
        cq.exporters.export(w, f"{OUT}/_r/{name}/{k}.stl", tolerance=0.15, angularTolerance=0.3)
# explosionado
EXP = {"cabezal_der": (25, 0, 0), "cabezal_izq": (-25, 0, 0), "tapa_lat_der": (70, 0, 0), "tapa_lat_izq": (-70, 0, 0),
       "pinon_der": (40, 0, 0), "pinon_izq": (-40, 0, 0), "balero_1": (15, 0, 0), "balero_2": (-15, 0, 0),
       "balero_3": (60, 0, 0), "balero_4": (-60, 0, 0), "collarin_der": (95, 0, 0), "collarin_izq": (-95, 0, 0),
       "volante": (130, 0, 0), "collarin_ext": (170, 0, 0), "perilla_1": (160, 0, 0), "perilla_2": (160, 0, 0), "perilla_3": (160, 0, 0),
       "eje_hex": (0, 0, 0), "separador_1": (20, 0, 0), "separador_2": (50, 0, 0), "separador_3": (-20, 0, 0), "separador_4": (-50, 0, 0), "placa_carro": (0, -40, 0), "REF_carro_MGN9H": (0, -55, 0),
       "deslizador": (0, -110, 0), "cremallera_der": (0, -80, 0), "cremallera_izq": (0, -80, 0), "REF_riel_MGN9": (0, -95, 0),
       "dedo_tope": (0, -110, -40), "montaje_8250": (0, -110, -60), "buje_roscado": (0, -110, -30), "REF_dremel_8250": (0, -170, 20),
       "socket": (0, 0, -40), "bloque_tope": (40, 0, 0), "REF_perfil_2020": (0, 0, 0)}
os.makedirs(f"{OUT}/_r/exp", exist_ok=True)
for k, w in allp.items():
    cq.exporters.export(w.translate(EXP.get(k, (0, 0, 0))), f"{OUT}/_r/exp/{k}.stl", tolerance=0.15, angularTolerance=0.3)
import subprocess; subprocess.run(["python3", "/home/claude/prensa/buje_stl.py"], check=True)
print("ok")
