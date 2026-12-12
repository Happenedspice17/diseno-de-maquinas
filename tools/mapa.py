#!/usr/bin/env python3
"""Genera MAPA.md: mapa del repo para que Claude no tenga que explorarlo.

Uso: python3 tools/mapa.py            regenera MAPA.md (una línea por carpeta)
     python3 tools/mapa.py <carpeta>  detalle de una carpeta: archivos, docstrings, columnas
Córrelo después de crear o mover archivos. Los enlaces sirven en GitHub y en Obsidian.
"""
import ast
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FUERA = {".git", "__pycache__", "node_modules", ".obsidian", "crudo", "respaldos", ".venv"}
MAX = 25


def ignorar(p):
    return any(parte in FUERA or parte.startswith(".") and parte != ".claude" for parte in p.relative_to(RAIZ).parts)


def primera_linea(readme):
    texto = readme.read_text(encoding="utf-8", errors="ignore").splitlines()
    for linea in texto[:15]:
        if linea.startswith("description:"):
            return linea.split(":", 1)[1].strip()[:140]
    for linea in texto:
        t = linea.strip().lstrip("#").strip()
        if t in ("---",) or ":" in t[:20] and t.split(":")[0].isidentifier():
            continue
        if t and not t.startswith(("<", "!", "[", "|", "-", "`")) and t.lower() != readme.parent.name.lower() + "/":
            return t[:140]
    return ""


def describe(p):
    if p.suffix == ".py":
        try:
            doc = ast.get_docstring(ast.parse(p.read_text(encoding="utf-8")))
            return (doc or "").splitlines()[0] if doc else ""
        except (SyntaxError, UnicodeDecodeError):
            return ""
    if p.suffix == ".tsv":
        with open(p, encoding="utf-8", errors="ignore") as f:
            cab = f.readline().strip().replace("\t", ", ")
            n = sum(1 for _ in f)
        return f"{n} filas · {cab[:100]}"
    if p.suffix == ".md":
        return primera_linea(p)
    return ""


def archivos_de(d):
    return sorted(f for f in d.iterdir() if f.is_file() and not ignorar(f) and f.name != "MAPA.md")


def detalle(rel):
    d = (RAIZ / rel).resolve()
    if not d.is_dir():
        sys.exit(f"No existe la carpeta {rel}")
    arch = archivos_de(d)
    for f in arch[:MAX * 4]:
        desc = describe(f)
        print(f"{f.relative_to(RAIZ).as_posix()}" + (f" — {desc}" if desc else ""))
    if len(arch) > MAX * 4:
        print(f"… {len(arch) - MAX * 4} archivos más")


def main():
    if len(sys.argv) > 1:
        return detalle(sys.argv[1])
    lineas = ["# Mapa del repo", "",
              "Generado por `python3 tools/mapa.py`. No editar a mano.",
              "Claude: lee esto antes de explorar; detalle de una carpeta con `python3 tools/mapa.py <carpeta>`.", "",
              "| Carpeta | Archivos | Qué hay |", "|---|--:|---|"]
    carpetas = [RAIZ] + sorted(d for d in RAIZ.rglob("*") if d.is_dir() and not ignorar(d)
                               and len(d.relative_to(RAIZ).parts) <= 2)
    for d in carpetas:
        total = sum(1 for f in d.rglob("*") if f.is_file() and not ignorar(f))
        if not total:
            continue
        rel = d.relative_to(RAIZ).as_posix() or "."
        readme = d / "README.md"
        if d == RAIZ:
            nota = "raíz: " + ", ".join(f.name for f in archivos_de(d) if f.suffix == ".md")
        elif readme.exists():
            nota = primera_linea(readme)
        else:
            nota = ", ".join(f.name for f in archivos_de(d)[:3]) + (" …" if len(archivos_de(d)) > 3 else "")
        enlace = f"[{rel}/]({readme.relative_to(RAIZ).as_posix()})" if readme.exists() and d != RAIZ else f"`{rel}/`"
        lineas.append(f"| {enlace} | {total} | {nota.replace('|', '/')[:110]} |")
    (RAIZ / "MAPA.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"MAPA.md: {len(lineas) - 7} carpetas")


if __name__ == "__main__":
    main()
