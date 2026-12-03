import json, os, glob, sys, subprocess
R = "/home/claude/prensa/out/_r"
IMG = "/home/claude/prensa/out/render"
COL = {"cabezal": "#5b7a99", "tapa_lat": "#4d6b8a", "placa_carro": "#7f97b3", "pinon": "#2f9e5b", "cremallera": "#e0582a",
       "deslizador": "#c8743a", "dedo": "#b5652f", "eje": "#3a3a48", "collarin": "#999", "volante": "#c9a227", "perilla": "#262626",
       "socket": "#6f9a80", "bloque": "#f2c442", "balero": "#c0c0c8", "separador": "#2f7f4a", "REF_perfil": "#707070",
       "REF_carro": "#202533", "REF_riel": "#111", "montaje": "#6f8fb0", "buje": "#d8c24a", "REF_dremel": "#dddddd", "REF_resortes": "#c22"}
def c(k):
    for p, v in COL.items():
        if k.startswith(p): return v
    return "#999"
def parts(folder, only=None, hide=(), hl=None, base=True):
    P = []
    for f in sorted(glob.glob(f"{R}/{folder}/*.stl")):
        k = os.path.basename(f)[:-4]
        if only and not any(k.startswith(o) for o in only): continue
        if any(k.startswith(h) for h in hide): continue
        p = {"f": f.replace("/home/claude", ""), "c": c(k)}
        if k.startswith("REF_dremel"): p.update(o=0.3, e=False)
        if hl is not None and not any(k.startswith(h) for h in hl):
            p["o"] = 0.18; p["e"] = False
        P.append(p)
    if base: P.append({"f": "/ref/s00.stl", "c": "#b9a57a"})
    return P
ISO = [560, -600, 450]; TGT = [0, 60, 175]
J = [
 {"parts": parts("arriba"), "cam": ISO, "tgt": TGT, "fov": 30, "out": f"{IMG}/01_ensamble_arriba.png"},
 {"parts": parts("abajo"), "cam": ISO, "tgt": TGT, "fov": 30, "out": f"{IMG}/02_ensamble_abajo.png"},
 {"parts": parts("arriba"), "cam": [620, 420, 380], "tgt": TGT, "fov": 30, "out": f"{IMG}/03_ensamble_trasera.png"},
 {"parts": parts("exp", base=False), "cam": [-700, -760, 560], "tgt": [0, 20, 175], "fov": 34, "out": f"{IMG}/04_explosionado.png"},
 {"parts": parts("arriba", hide=("tapa_lat_der", "cabezal_der", "volante", "perilla", "collarin_ext", "REF_dremel")), "cam": [430, -330, 330], "tgt": [20, 70, 200], "fov": 30, "out": f"{IMG}/05_corte_engrane.png"},
 {"parts": parts("arriba", base=False), "cam": [900, 85, 200], "tgt": [0, 85, 190], "ortho": 160, "out": f"{IMG}/06_lateral_arriba.png"},
 {"parts": parts("abajo", base=False), "cam": [900, 85, 200], "tgt": [0, 85, 190], "ortho": 160, "out": f"{IMG}/07_lateral_abajo.png"},
 {"parts": parts("arriba", base=False), "cam": [0, -900, 200], "tgt": [0, 85, 190], "ortho": 160, "out": f"{IMG}/08_frontal.png"},
]
# pasos del manual
S = [
 ("m01_socket", ["socket", "REF_perfil"], ["socket"]),
 ("m02_carro", ["socket", "REF_perfil", "placa_carro", "REF_carro"], ["placa_carro", "REF_carro"]),
 ("m03_cabezal", ["socket", "REF_perfil", "placa_carro", "REF_carro", "cabezal"], ["cabezal"]),
 ("m04_baleros_int", ["REF_perfil", "placa_carro", "REF_carro", "cabezal", "balero_1", "balero_2"], ["balero_1", "balero_2"]),
 ("m05_pinones_eje", ["REF_perfil", "placa_carro", "REF_carro", "cabezal", "balero_1", "balero_2", "pinon", "separador", "eje"], ["pinon", "separador", "eje"]),
 ("m06_tapas", ["REF_perfil", "placa_carro", "REF_carro", "cabezal", "balero", "pinon", "separador", "eje", "tapa_lat", "collarin_der", "collarin_izq"], ["tapa_lat", "balero_3", "balero_4", "collarin_der", "collarin_izq"]),
 ("m07_deslizador", ["deslizador", "REF_riel", "cremallera", "dedo"], ["deslizador", "REF_riel", "cremallera", "dedo"]),
 ("m08_montaje", ["deslizador", "REF_riel", "cremallera", "dedo", "montaje", "buje", "REF_dremel"], ["montaje", "buje", "REF_dremel"]),
 ("m09_unir", None, ["deslizador", "REF_riel", "cremallera", "dedo", "montaje", "buje"]),
 ("m10_volante", None, ["volante", "perilla", "collarin_ext"]),
 ("m11_resortes_tope", None, ["REF_resortes", "bloque_tope"]),
]
for nm, only, hl in S:
    cam = [-480, -520, 420] if nm not in ("m07_deslizador", "m08_montaje") else [-300, 420, 330]
    tg = [0, 60, 180] if nm not in ("m07_deslizador", "m08_montaje") else [0, 30, 190]
    if nm == "m11_resortes_tope": cam = [520, -480, 300]
    J.append({"parts": parts("arriba", only=only, hl=hl, base=(only is None)), "cam": cam, "tgt": tg, "fov": 30, "out": f"{IMG}/{nm}.png"})
json.dump(J, open("/home/claude/prensa/jobs.json", "w"))
subprocess.run(["node", "/home/claude/render/shot.js", "/home/claude/prensa/jobs.json"], check=True)
