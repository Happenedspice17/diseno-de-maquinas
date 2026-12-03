"""Catalog renders (three.js via Playwright) + projected annotation points."""
import glob, os, json, subprocess, math

R = "/prensa/out/_r"
OUT = "/home/claude/catalog/img"
os.makedirs(OUT, exist_ok=True)

DARK, MID, ACC, KNOB = "#4a525d", "#606a76", "#ee6a1f", "#25292e"
COL = [("cabezal", DARK), ("tapa_lat", "#555e69"), ("placa_carro", MID), ("deslizador", "#5b6470"), ("socket", DARK),
       ("montaje_8250", "#3d444d"), ("buje", "#3d444d"), ("dedo", MID), ("bloque_tope", ACC), ("pinon", ACC), ("cremallera", ACC),
       ("volante", ACC), ("perilla", KNOB), ("eje", "#8f979f"), ("balero", "#c3c8ce"), ("collarin", "#a2a9b0"),
       ("separador", "#a2a9b0"), ("REF_riel", "#b7bdc4"), ("REF_carro", "#7c838b"), ("REF_perfil", "#cdd2d7"),
       ("REF_resortes", "#d3d7db"), ("REF_dremel", "#3a4149")]
METAL = ("eje", "balero", "collarin", "separador", "REF_riel", "REF_carro", "REF_perfil", "REF_resortes")

def col(k):
    for p, c in COL:
        if k.startswith(p): return c
    return "#888888"

def parts(folder="arriba", hide=(), ghost=(), ghost_o=0.18, base=True, extra=()):
    P = []
    for f in sorted(glob.glob(f"/home/claude{R}/{folder}/*.stl")):
        k = os.path.basename(f)[:-4]
        if any(k.startswith(h) for h in hide): continue
        p = {"f": f.replace("/home/claude", ""), "c": col(k), "eo": 0.35}
        if k.startswith(METAL): p.update(mt=0.55, rg=0.35)
        if k.startswith("REF_dremel"): p.update(eo=0.15)
        if any(k.startswith(g) for g in ghost): p.update(o=ghost_o, e=False)
        P.append(p)
    if base: P.append({"f": "/ref/s00.stl", "c": "#9a9ea4", "eo": 0.25})
    return P + list(extra)

def job(name, parts_, cam, tgt, fov=28, w=1600, h=1200, pts=(), ortho=None, clip=None):
    j = {"name": name, "out": f"{OUT}/{name}.png", "parts": parts_, "cam": cam, "tgt": tgt, "fov": fov, "w": w, "h": h, "pts": [list(p) for p in pts]}
    if ortho: j["ortho"] = ortho
    if clip: j["clip"] = clip
    return j

J = []
# 1 hero
J.append(job("hero", parts(), [620, -800, 430], [5, 35, 145], 27, 1600, 1900))
# 2 dimension views (orthographic)
J.append(job("front", parts(), [0, -2000, 160], [0, 0, 160], w=1000, h=1300, ortho=200,
             pts=[(-120, -140, -18), (120, -140, -18), (-120, -140, 336), (0, 0, 336), (0, 0, -18), (120, -140, 0)]))
J.append(job("side", parts(), [2000, 0, 160], [0, 0, 160], w=1000, h=1300, ortho=200,
             pts=[(120, -140, -18), (120, 140, -18), (0, 0, 336), (120, 0, -18)]))
# 3 mechanism cut-away (right head half, right cover and right collar hidden; handwheel ghosted)
MECH_PTS = {"wheel": (99, 33, 230), "shaft": (60, 85, 200), "pinion": (30, 70, 214), "rack": (30, 52, 262),
            "bearing": (11, 85, 214), "slider": (-20, 30, 285), "rail": (0, 46, 292), "spring": (52, 37, 195),
            "carriage": (0, 52, 222), "stop": (21, 113, 62), "finger": (22, 80, 120), "dremel": (0, -24, 150), "column": (0, 115, 30)}
J.append(job("mech", parts(hide=("cabezal_der", "tapa_lat_der", "collarin_der", "collarin_ext"), ghost=("volante", "perilla", "REF_dremel", "montaje_8250", "buje"), ghost_o=0.16),
             [520, -430, 360], [0, 70, 185], 27, 1600, 1400, pts=MECH_PTS.values()))
# 4 exploded
J.append(job("exploded", parts("exp", base=False), [-640, -820, 520], [0, 60, 170], 28, 1600, 1400))
# 5 prototype features: right side cover + head (outside view)
FEAT_PTS = {"boss_spring": (56, 37, 210), "cover_insert": (56, 84, 145), "bearing_seat": (56, 85, 200), "head": (0, 66, 255),
            "knob_fillet": (117, 33, 230)}
J.append(job("cover", parts(hide=("REF_dremel", "buje"), base=False), [430, -330, 300], [40, 70, 205], 24, 1400, 1200, pts=FEAT_PTS.values()))
# 6 molded parts (local coordinates)
WHEEL_PTS = {"rib_spoke": (38, 0, 4), "hub_ribs": (14, 8, 2), "boss": (60, 0, 2), "gusset": (21, 11.5, 2), "wall": (42, 6.5, 2), "fillet": (45, 8, 10)}
wp = [(x * math.cos(math.radians(90)) - y * math.sin(math.radians(90)), x * math.sin(math.radians(90)) + y * math.cos(math.radians(90)), z) for x, y, z in WHEEL_PTS.values()]
J.append(job("wheel_back", [{"f": "/render/cat/wheel_molded.stl", "c": ACC, "eo": 0.4}], [60, -125, -265], [0, 14, 5], 30, 1300, 1200, pts=wp))
RACK_PTS = {"pocket": (12.5, 0, 24.5), "boss": (12.5, 0, 37), "rib": (5, 0, 70), "teeth": (12.5, 16, 60), "wall": (24, 0, 60)}
J.append(job("rack_back", [{"f": "/render/cat/rack_molded.stl", "c": ACC, "eo": 0.4}], [-90, -160, 150], [12, 6, 56], 26, 1000, 1200, pts=RACK_PTS.values()))
GEAR_PTS = {"web": (0, 15, 12.5), "rib": (12.7, 7.3, 20), "rim": (0, -20, 22), "hub": (-9, 3, 25), "tooth": (28, 0, 25)}
J.append(job("gear", [{"f": "/render/cat/gear_molded.stl", "c": ACC, "eo": 0.4}], [70, -90, 120], [0, 0, 10], 28, 1000, 1000, pts=GEAR_PTS.values()))
# 7 soldering-iron accessory (bushing L40 + iron), assembly context
C = "/render/cautin"
IRON = [{"f": f"{C}/s3_mango.stl", "c": "#1f2226", "eo": 0.2}, {"f": f"{C}/s3_pantalla.stl", "c": "#9fd3a0", "e": False},
        {"f": f"{C}/s3_nuez.stl", "c": "#b9bfc7", "mt": 0.6}, {"f": f"{C}/s3_barril.stl", "c": "#d6dbe1", "mt": 0.6},
        {"f": f"{C}/s3_punta.stl", "c": "#c8a24a", "mt": 0.6}, {"f": f"{C}/s3_cable.stl", "c": "#111111", "e": False},
        {"f": "/prensa/cautin/buje_cautin_B21.2_opresores_L40.stl", "c": ACC, "eo": 0.35}]
J.append(job("iron", parts(hide=("REF_dremel", "buje")) + IRON, [-420, -560, 360], [0, 40, 150], 26, 1300, 1500))

if __name__ == "__main__":
    import sys
    only = sys.argv[1:]
    jobs = [j for j in J if not only or j["name"] in only]
    json.dump(jobs, open("/home/claude/catalog/jobs.json", "w"))
    r = subprocess.run(["node", "/home/claude/render/shot_cat.js", "/home/claude/catalog/jobs.json", "/home/claude/catalog/proj_new.json"],
                       capture_output=True, text=True, cwd="/home/claude/render")
    print(r.stdout[-2000:], r.stderr[-2000:])
    P = json.load(open("/home/claude/catalog/proj.json")) if os.path.exists("/home/claude/catalog/proj.json") else {}
    P.update(json.load(open("/home/claude/catalog/proj_new.json")))
    names = {"mech": list(MECH_PTS), "cover": list(FEAT_PTS), "wheel_back": list(WHEEL_PTS), "rack_back": list(RACK_PTS), "gear": list(GEAR_PTS)}
    P["_names"] = names
    json.dump(P, open("/home/claude/catalog/proj.json", "w"), indent=0)
