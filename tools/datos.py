"""Un solo punto de entrada para leer y preparar los datos del proyecto (prensa AXIS-60).

Cada comando hace la lectura completa en una llamada y imprime un resumen corto (o JSON con --json),
para que Claude corra un comando en vez de abrir archivos uno por uno.

    python3 tools/datos.py estado             # pendientes abiertos + entregables (archivos y tamaño)
    python3 tools/datos.py piezas             # piezas de la V3: tamaño (mm) y volumen (cm3), de cad/v3/piezas_info.json
    python3 tools/datos.py interferencias     # barrido 0-60 mm de cad/v3/interferencias_barrido.json
    python3 tools/datos.py entregables 03     # archivos de una carpeta de entregables/ (prefijo o nombre)
    python3 tools/datos.py rutas              # scripts que aún usan rutas /home/claude/... y a qué carpeta del repo van
    python3 tools/datos.py enlazar            # crea en /home/claude la estructura que esperan esos scripts (enlaces)
    python3 tools/datos.py catalogo           # regenera el catálogo AXIS-60 (catalog/build_catalog.py)
    python3 tools/datos.py revisar            # rutas citadas en CLAUDE.md existen + barrido sin choques nuevos (sale 1 si falla)
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ENT = RAIZ / "entregables"
V3 = RAIZ / "cad" / "v3"
# Rutas del contenedor original -> carpeta del repo (tabla de CLAUDE.md)
MAPA = {
    "prensa/v4": "cad/v4",
    "prensa/cautin": "cad/cautin",
    "prensa": "cad/v3",
    "stl_in": "cad/referencia",
    "ref": "cad/referencia",
    "render": "render",
    "catalog": "cad/catalogo",
}
EXT = {".py", ".js"}


def salida(datos, como_json, texto):
    print(json.dumps(datos, ensure_ascii=False) if como_json else texto)


def mb(n):
    return f"{n / 1e6:.1f} MB" if n >= 1e5 else f"{n / 1e3:.0f} kB"


def pendientes():
    sec, abiertos = "", {}
    for linea in (RAIZ / "docs" / "PENDIENTES.md").read_text(encoding="utf-8").splitlines():
        if linea.startswith("## "):
            sec = linea[3:].strip()
        elif linea.strip().startswith("- [ ]"):
            abiertos.setdefault(sec, []).append(linea.strip()[6:])
    return abiertos


def carpetas():
    filas = []
    for d in sorted(p for p in ENT.iterdir() if p.is_dir()):
        archivos = [f for f in d.rglob("*") if f.is_file()]
        filas.append({"carpeta": d.name, "archivos": len(archivos), "bytes": sum(f.stat().st_size for f in archivos)})
    return filas


def cmd_estado(a):
    p, c = pendientes(), carpetas()
    lineas = [f"Pendientes abiertos ({sum(map(len, p.values()))}):"]
    lineas += [f"  {s}: " + " | ".join(v) for s, v in p.items()]
    lineas.append("Entregables: " + "; ".join(f"{f['carpeta']} {f['archivos']} arch. {mb(f['bytes'])}" for f in c))
    salida({"pendientes": p, "entregables": c}, a.json, "\n".join(lineas))


def cmd_piezas(a):
    d = json.loads((V3 / "piezas_info.json").read_text(encoding="utf-8"))
    filas = [{"pieza": k, "mm": v.get("size"), "cm3": v.get("vol_cm3")} for k, v in d.items()]
    tot = round(sum(f["cm3"] or 0 for f in filas), 1)
    texto = "\n".join(f"{f['pieza']}: {' x '.join(f'{x:g}' for x in f['mm'] or [])} mm, {f['cm3']} cm3" for f in filas)
    salida({"piezas": filas, "total_cm3": tot}, a.json, f"{texto}\nTotal: {tot} cm3 en {len(filas)} piezas")


def cmd_interferencias(a):
    d = json.loads((V3 / "interferencias_barrido.json").read_text(encoding="utf-8"))
    choques = {z: v for z, v in d.items() if v}
    texto = (f"{len(d)} posiciones, {len(choques)} con choque" + "".join(
        f"\n  {z}: " + "; ".join(f"{p1} con {p2} {vol} mm3" for p1, p2, vol in v) for z, v in choques.items()))
    salida(choques, a.json, texto)


def cmd_entregables(a):
    dirs = [d for d in ENT.iterdir() if d.is_dir() and (not a.carpeta or d.name.startswith(a.carpeta))]
    if not dirs:
        sys.exit(f"sin carpeta que empiece con {a.carpeta!r} en entregables/")
    filas = [{"archivo": str(f.relative_to(ENT)), "bytes": f.stat().st_size}
             for d in sorted(dirs) for f in sorted(d.rglob("*")) if f.is_file()]
    salida(filas, a.json, "\n".join(f"{f['archivo']}  {mb(f['bytes'])}" for f in filas))


def destino(ruta):
    """Carpeta del repo para una ruta del contenedor; None si no hay equivalente claro."""
    if ruta == "prensa/out" or ruta.startswith("prensa/out/") or ruta.startswith("prensa/v4/out"):
        return "salida (se genera, no está en el repo)"
    for viejo, nuevo in MAPA.items():
        if ruta == viejo or ruta.startswith(viejo + "/"):
            resto = ruta[len(viejo):]
            primero = resto.strip("/").split("/")[0]
            if viejo == "prensa" and primero and not (V3 / primero).exists():
                return None
            return nuevo + resto
    return None


def cmd_rutas(a):
    patron = re.compile(r"/home/claude/([\w./{}-]*)")
    filas = []
    for f in sorted(RAIZ.rglob("*")):
        if f.suffix not in EXT or "node_modules" in f.parts or f.resolve() == Path(__file__).resolve():
            continue
        rutas = sorted(set(patron.findall(f.read_text(encoding="utf-8", errors="ignore"))))
        if rutas:
            filas.append({"script": str(f.relative_to(RAIZ)),
                          "rutas": {"/home/claude/" + r: destino(r.rstrip("/")) for r in rutas}})
    texto = "\n".join(f"{x['script']}: " + ", ".join(f"{k} -> {v or '?'}" for k, v in x["rutas"].items())
                      for x in filas)
    salida(filas, a.json, f"{texto}\n{len(filas)} scripts con rutas absolutas")


def enlazar(base):
    """Arma en `base` la estructura del contenedor original con enlaces al repo. No toca lo que ya existe."""
    hechos, saltados = [], []
    prensa = base / "prensa"
    if prensa.exists() and not prensa.is_dir():
        saltados.append(str(prensa))
    else:
        prensa.mkdir(parents=True, exist_ok=True)
        (prensa / "out").mkdir(exist_ok=True)
        pares = [(prensa / f.name, f) for f in V3.iterdir()]
        pares += [(prensa / "v4", RAIZ / "cad" / "v4"), (prensa / "cautin", RAIZ / "cad" / "cautin")]
        pares += [(base / n, RAIZ / MAPA[n]) for n in ("stl_in", "ref", "render", "catalog")]
        for enlace, real in pares:
            if enlace.exists() or enlace.is_symlink():
                saltados.append(str(enlace))
            else:
                enlace.symlink_to(real)
                hechos.append(str(enlace))
    return hechos, saltados


def cmd_enlazar(a):
    hechos, saltados = enlazar(Path(a.base))
    salida({"creados": hechos, "ya_existian": saltados}, a.json,
           f"{len(hechos)} enlaces creados en {a.base}; {len(saltados)} ya existían y no se tocaron"
           + ("\n  " + "\n  ".join(saltados) if saltados else ""))


def cmd_catalogo(a):
    res = subprocess.run([sys.executable, str(RAIZ / "catalog" / "build_catalog.py")], cwd=RAIZ / "catalog")
    sys.exit(res.returncode)


TOPE = {("dedo_tope", "bloque_tope")}  # el tope de profundidad: su contacto en z40-60 es esperado


def cmd_revisar(a):
    fallas = []
    texto = (RAIZ / "CLAUDE.md").read_text(encoding="utf-8")
    for ruta in sorted(set(re.findall(r"`((?:cad|catalog|docs|docs_fuente|render|entregables|insumos|tools)/[^`\s<>]*)`", texto))):
        if not (RAIZ / ruta).exists():
            fallas.append(f"CLAUDE.md cita {ruta} y no existe")
    d = json.loads((V3 / "interferencias_barrido.json").read_text(encoding="utf-8"))
    for z, v in d.items():
        for p1, p2, vol in v:
            if (p1, p2) not in TOPE and (p2, p1) not in TOPE:
                fallas.append(f"choque nuevo en {z}: {p1} con {p2} {vol} mm3")
    salida({"ok": not fallas, "fallas": fallas}, a.json, "\n".join(fallas) or "OK: rutas de CLAUDE.md y barrido sin choques nuevos")
    sys.exit(1 if fallas else 0)


def main():
    p = argparse.ArgumentParser(prog="datos.py", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for nombre, fn, ayuda in [("estado", cmd_estado, "pendientes abiertos y entregables"),
                              ("piezas", cmd_piezas, "piezas de la V3 (tamaño y volumen)"),
                              ("interferencias", cmd_interferencias, "barrido de interferencias 0-60 mm"),
                              ("rutas", cmd_rutas, "scripts con rutas /home/claude/... y su carpeta en el repo"),
                              ("revisar", cmd_revisar, "rutas de CLAUDE.md y barrido sin choques nuevos")]:
        s = sub.add_parser(nombre, help=ayuda)
        s.add_argument("--json", action="store_true")
        s.set_defaults(fn=fn)
    s = sub.add_parser("entregables", help="archivos de entregables/ (todas o una carpeta)")
    s.add_argument("carpeta", nargs="?", default="")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_entregables)
    s = sub.add_parser("enlazar", help="crea la estructura /home/claude/... con enlaces al repo")
    s.add_argument("--base", default="/home/claude")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_enlazar)
    s = sub.add_parser("catalogo", help="regenera el catálogo AXIS-60 (HTML -> PDF con Chrome)")
    s.set_defaults(fn=cmd_catalogo)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
