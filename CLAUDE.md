# CLAUDE.md — Prensa de precisión para Dremel (Equipo 3, Diseño de Máquinas, UP)

Contexto para Claude Code. Léelo antes de tocar cualquier archivo.

## Quién y para qué
- Equipo 3, Diseño de Máquinas (otoño 2026), Universidad Panamericana. Profesor: José Antonio Souza Jiménez.
- Integrantes: Ian Carlo Olivares Chávez, Carlos Emiliano Escamilla Garibay (Charles), Manuel Harari López.
- Proyecto: prensa de banco (taladro vertical) que sujeta un Dremel 8250. Nombre comercial en el catálogo: **AXIS-60**.
- Idioma de trabajo: español. El catálogo final va en inglés (lo pide la rúbrica).

## Cómo quiere Charles las respuestas
- Directas y cortas, sin preámbulo ni resumen final.
- Código: solo el bloque cambiado con 1–2 líneas de contexto, no el archivo completo, salvo que lo pida.
- Sin explicaciones salvo que escriba "EXPLICAR". Si ves un bug o riesgo grave, avísalo en una línea.
- Si falta un dato clave, pregunta una sola cosa.

## Rutas: lee MAPA.md antes de explorar
`MAPA.md` es el mapa del repo (una línea por carpeta). Detalle de una carpeta: `python3 tools/mapa.py <carpeta>`. No recorras el repo con find/ls ni leas archivos que la ruta no pide. Tras crear, mover o borrar archivos corre `python3 tools/mapa.py` y sube `MAPA.md`. Si una tarea se repite y no tiene ruta, agrégala a la tabla de abajo.

## Datos: scripts primero
Todo dato que entra o sale va por `python3 tools/datos.py`. No abras JSON, PENDIENTES ni carpetas de `entregables/` a mano si un comando ya da la respuesta. Si una operación se repite y no hay script, agrégala como subcomando de `tools/datos.py`, a la tabla y a `tools/README.md`. Todos aceptan `--json`. Estándar: `plantilla-proyectos` (ESTANDAR.md).

| Pide | Haz |
|---|---|
| ¿Dónde está algo? | `MAPA.md` → `python3 tools/mapa.py <carpeta>` |
| ¿Cómo va el proyecto? | `python3 tools/datos.py estado` (pendientes abiertos + entregables) |
| Piezas V3 (tamaño, volumen) | `python3 tools/datos.py piezas` |
| ¿Algo choca en el barrido 0–60 mm? | `python3 tools/datos.py interferencias` |
| Archivos de un entregable | `python3 tools/datos.py entregables 03` |
| Correr un script viejo con rutas `/home/claude/...` | `python3 tools/datos.py rutas` para verlas · `python3 tools/datos.py enlazar` para armar los enlaces |
| Regenerar el catálogo | `python3 tools/datos.py catalogo` |

## Versiones
| Versión | Qué es | Estado |
|---|---|---|
| V1 | Concepto inicial | Solo CAD (`insumos/fotos/concepto_previo_CAD.jpg`) |
| V2 | Palanca con ranura y rodillos, Dremel 3300 | Impresa; falló (faltaron barrenos, anclajes de resortes, ranura débil) |
| V3 | Doble piñón–cremallera, eje hex ½", riel MGN9H, Dremel 8250, todo en PLA | **Prototipo actual** (modelo CAD "C2") |
| V4 | Versión industrial en metal (base de hierro fundido, cabezal de Al fundido, engranes 1045 tallados) | Solo CAD y documentos (presentada 26/11/2026) |
| Accesorio | Buje para cautín (P17-C) que entra en la abrazadera P16 | Impreso y probado con un cautín 908S |

## Estructura del repo
```
cad/v3/          modelo paramétrico CadQuery de la V3 (prensa_c2.py) + export, barrido de interferencias, planos
cad/v4/          modelo V4 metal (prensa_v4.py) + check/export
cad/cautin/      buje del cautín (buje_cautin.py = versión vigente) + versiones previas y checks
cad/referencia/  STL/STEP de piezas conservadas (base, socket, montaje Dremel 3300, etc.)
cad/catalogo/    piezas "para inyección" (molded.py), renders y generador del catálogo v1
catalog/         generador vigente del catálogo AXIS-60 (build_catalog.py, HTML→PDF con Chrome), img/ y photos/
docs_fuente/     generadores: reporte (python-docx), memoria y BOM (reportlab/openpyxl), presentación (pptxgenjs), manual
render/          visor three.js headless (cat.html/index.html + shot*.js vía Playwright)
entregables/     PDFs, PPTX, DOCX, XLSX, STEP, STL y renders ya generados
insumos/         fotos reales, rúbricas y formato del reporte
docs/            ESPECIFICACIONES.md, HISTORIA.md, PENDIENTES.md
```

## Sistema de coordenadas (V3, `prensa_c2.py`)
- Origen: eje del Dremel sobre la cara superior de la base. **X** a la derecha del usuario, **Y** hacia la columna (atrás), **Z** arriba. mm.
- Home (deslizador arriba) = `dz = 0`; carrera `STROKE = 60` hacia abajo.
- Eje del piñón: `Y_S = 85.34`, `ZS = 200`. Línea de paso de la cremallera `Y_PL = 58`.
- Deslizador: cara frontal `Y_SF = 29`, trasera (riel) `Y_SB = 45`, Z 90–300.
- Cabezal: Y 63–127, Z 130–270, partido en dos mitades en X = 0.
- Perfil 2020: cara frontal `Y_PF = 105`. Abrazadera P16: cara inferior `Z_MT = 80`.
- Holguras FDM: tornillo +0.3, cajas +0.5, inserto M3 Ø4.1 × 5.7, hex ½" +0.3.

## Rutas absolutas (importante)
Los scripts se escribieron en un contenedor con esta estructura y usan rutas absolutas:
| En el contenedor | En este repo |
|---|---|
| `/home/claude/prensa/prensa_c2.py` | `cad/v3/prensa_c2.py` |
| `/home/claude/prensa/v4/` | `cad/v4/` |
| `/home/claude/prensa/cautin/` | `cad/cautin/` |
| `/home/claude/prensa/out/` | salida de `cad/v3/export.py` (STL, STEP, `_r/` para renders) |
| `/home/claude/stl_in/`, `/home/claude/ref/` | `cad/referencia/` |
| `/home/claude/render/` | `render/` (+ `npm install` para `three`) |
| `/home/claude/catalog/` | `cad/catalogo/` |

Antes de correr algo, cambia esas rutas por una variable `ROOT` o crea enlaces simbólicos. `sys.path.insert(0, "/home/claude/prensa")` aparece en varios scripts.

## Dependencias
- Python: `cadquery`, `trimesh`, `manifold3d`, `numpy`, `pillow`, `reportlab`, `python-docx`, `openpyxl`, `playwright`.
- Node: `three@0.160` (render), `pptxgenjs` (presentación), `playwright`.
- Render headless: Chromium con `--use-gl=swiftshader`. `shot_cat.js` sirve los archivos con `page.route` (no necesita servidor); `shot.js` espera un `http.server` en el puerto 8765 con raíz en el directorio padre de `render/`.

## Reglas de diseño que ya se acordaron
- Tornillería del kit: M3, M4 y M5, **largo máximo 20 mm** (no hay M3×10). Insertos térmicos M3 a ≈190 °C.
- Perfil 2020: barreno central Ø4.2 (machuelo M5). Un barreno de 5.5 mm no es métrico: pija #14 o M6 formador.
- Resortes: uno por lado, perno superior fijo en Z 210 con M3×12 y tuerca en la cara interior de la tapa; realce exterior Ø10 × 2 mm para que el M3×12 quede justo. La horquilla de la tapa es **maciza** (sin ranura).
- Toda pieza nueva se revisa con intersección booleana contra el ensamble en 7 posiciones (0–60 mm cada 10).
- Ninguna pieza de la V3 puede pasar de la cama de la Bambu Lab A2L.

## Buje del cautín (vigente)
- Archivo: `cad/cautin/buje_cautin.py` → `entregables/06_Accesorio_Cautin/STL/P17C_buje_cautin_FINAL_opresores_M5.stl`.
- Abajo: mismo perfil que la P17 (Ø34, cono, cuello Ø28.4) → entra a la P16 **por abajo** y pasa el agujero Ø29. Nada puede sobresalir de Ø28.4 arriba de la P16.
- Barreno de agarre Ø21.2 (`APRIETE = -0.2`), largo de agarre 40 mm (`H_AGARRE`), tope inferior Ø17.5, paso Ø22.
- 3 opresores M5 a 120° (270°, 30°, 150°; ninguno apunta al deslizador), barreno Ø4.4, centro 25 mm arriba del tope.
- Una sola pieza (sin collarín ni ranuras: Charles las descartó).
