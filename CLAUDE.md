# CLAUDE.md — AXIS-60, prensa de precisión para Dremel (Equipo 3, Diseño de Máquinas, UP)

- Equipo 3, Diseño de Máquinas (otoño 2026, Shigley), UP. Profesor: José Antonio Souza Jiménez. Integrantes: Ian Carlo Olivares Chávez, Carlos Emiliano Escamilla Garibay (Charles), Manuel Harari López.
- Prensa de banco (taladro vertical) para Dremel 8250; también pone insertos con un cautín. Nombre comercial: **AXIS-60**.
- Semestre terminado: el repo es archivo del proyecto. Trabajo en español; el catálogo va en inglés (rúbrica).

## Trabajo completo
Charles no revisa GitHub: lo que entregues es lo que queda. Por eso:
- **Termina, no te detengas en el primer paso.** Una tarea acaba cuando el resultado existe y lo verificaste: corre el script, la prueba, el render o el export, lee la salida y arregla lo que falle antes de reportar.
- **Si algo falla, busca otra vía** (otro comando, otro script, otra fuente) antes de decir que no se puede. Di qué probaste.
- **Decide tú lo reversible** (nombres, carpetas, formato, el valor por defecto razonable) y di en una línea qué elegiste. Pregunta solo lo que cuesta dinero, se publica o no se puede deshacer.
- **PRs:** rama → commit → PR → `python3 tools/datos.py revisar` en verde → merge tú (squash) y borra la rama. Este repo no tiene checks en GitHub; si `revisar` falla, arréglalo en la misma rama.
- **Deja el repo mejor que como lo encontraste:** si falta una ruta, un script o una regla, o una está mal, arréglala en el mismo PR (tabla "Pide → Haz", `tools/README.md`, `MAPA.md`).
- **Cierra con el siguiente paso:** al reportar, di qué sigue; si es reversible y está dentro del repo, hazlo.

## Respuestas
- Respuestas a Charles: directas y cortas, sin preámbulo ni resumen final. Sin explicaciones salvo que escriba "EXPLICAR"; un bug o riesgo grave, en una línea.
- README, catálogo y docs: completos y profesionales, para quien los lea.
- Código en el chat: solo el bloque cambiado con 1–2 líneas de contexto.

## Pide → Haz
Rutas: `MAPA.md` primero. Datos: por `tools/datos.py` (todo con `--json`); si una operación se repite, agrégala como subcomando, aquí y en `tools/README.md`. Tras crear/mover/borrar archivos: `python3 tools/mapa.py` y sube `MAPA.md`.

| Pide | Haz | Terminado cuando |
|---|---|---|
| ¿Dónde está algo? | `python3 tools/mapa.py <carpeta>` · `mapa.py def <nombre>` · `mapa.py usa <texto>` | lees solo las líneas que da |
| ¿Cómo va el proyecto? | `python3 tools/datos.py estado` | pendientes + entregables |
| Piezas V3 (tamaño, volumen) | `python3 tools/datos.py piezas` | |
| ¿Algo choca en 0–60 mm? | `python3 tools/datos.py interferencias` | solo el par del tope (ver abajo) |
| Archivos de un entregable | `python3 tools/datos.py entregables 03` | |
| Correr un script con rutas `/home/claude/...` | `python3 tools/datos.py rutas` · `python3 tools/datos.py enlazar` | los enlaces existen |
| Cambiar la V3 y revisar choques | `datos.py enlazar` → `python3 cad/v3/sweep.py` (reescribe `interferencias_barrido.json`) → `datos.py revisar` | `revisar` sale 0 |
| Exportar STL/STEP de la V3 | `datos.py enlazar` → `python3 cad/v3/export.py <salida>` | STL abren y caben en la A2L |
| Buje de cautín nuevo | `python3 cad/cautin/buje_cautin.py <D_mango> <salida.stl>` | revisado contra la P16 |
| Regenerar el catálogo | `python3 tools/datos.py catalogo` | HTML sin error; PDF solo si hay Chrome/Edge (si no, avisa y abre `catalog/catalog.html`) |
| Antes de mergear | `python3 tools/datos.py revisar` | sale 0 |
| Contexto fijo | `python3 tools/mapa.py costo` | < 15 KB |

## Versiones
| Versión | Qué es | Estado |
|---|---|---|
| V1 | Concepto inicial | Solo CAD (`insumos/fotos/concepto_previo_CAD.jpg`) |
| V2 | Palanca con ranura y rodillos, Dremel 3300 | Impresa; falló (faltaron barrenos, anclajes de resortes, ranura débil) |
| V3 | Doble piñón–cremallera, eje hex ½", riel MGN9H, Dremel 8250, todo PLA | **Prototipo final** (CAD "C2", `cad/v3/prensa_c2.py`) |
| V4 | Industrial en metal (base hierro fundido, cabezal Al fundido, engranes 1045 tallados) | Solo CAD y docs (`cad/v4/`, presentada 26/11/2026) |
| Accesorio | Buje para cautín (P17-C) en la abrazadera P16 | Impreso y probado con cautín 908S |

Vigentes: catálogo = `catalog/build_catalog.py` (`cad/catalogo/` es el v1); buje = `cad/cautin/buje_cautin.py`; los `*_pre*.py` y `buje_cautin_v*.py` son versiones previas. Generadores de documentos en `docs_fuente/`; render three.js en `render/`.

## Sistema de coordenadas (V3, `prensa_c2.py`, mm)
- Origen: eje del Dremel sobre la cara superior de la base. **X** a la derecha del usuario, **Y** hacia la columna (atrás), **Z** arriba.
- Home (deslizador arriba) = `dz = 0`; carrera `STROKE = 60` hacia abajo.
- Eje del piñón `Y_S = 85.34`, `ZS = 200`. Línea de paso de la cremallera `Y_PL = 58`.
- Deslizador: cara frontal `Y_SF = 29`, trasera (riel) `Y_SB = 45`, Z 90–300.
- Cabezal: Y 63–127, Z 130–270, partido en dos mitades en X = 0.
- Perfil 2020: cara frontal `Y_PF = 105`. Abrazadera P16: cara inferior `Z_MT = 80`.
- Holguras FDM: tornillo +0.3, cajas +0.5, inserto M3 Ø4.1 × 5.7, hex ½" +0.3.

## Rutas absolutas
Los scripts CAD/render usan rutas del contenedor original (`/home/claude/prensa/` = `cad/v3/`, `prensa/v4/` = `cad/v4/`, `prensa/cautin/` = `cad/cautin/`, `prensa/out/` = salida, `stl_in/` y `ref/` = `cad/referencia/`, `render/`, `catalog/` = `cad/catalogo/`). `datos.py enlazar` arma esos enlaces sin tocar lo que ya existe; `datos.py rutas` lista cada script. Pendiente: cambiarlas por una variable `ROOT`.

## Dependencias
- Python: `cadquery`, `trimesh`, `manifold3d`, `numpy`, `pillow`, `reportlab`, `python-docx`, `openpyxl`, `playwright`. Si falta alguna, instálala con pip y sigue.
- Node: `three@0.160` (`npm install` en `render/`), `pptxgenjs`, `playwright`.
- Render headless: Chromium con `--use-gl=swiftshader`. `shot_cat.js` sirve archivos con `page.route` (sin servidor); `shot.js` espera `http.server` en el puerto 8765 con raíz en el padre de `render/`.

## Reglas de diseño acordadas
- Tornillería del kit: M3, M4, M5, **largo máximo 20 mm** (no hay M3×10). Insertos térmicos M3 a ≈190 °C.
- Perfil 2020: barreno central Ø4.2 (machuelo M5). Un barreno de 5.5 mm no es métrico: pija #14 o M6 formador.
- Resortes: uno por lado, perno superior fijo en Z 210 con M3×12 y tuerca en la cara interior de la tapa; realce exterior Ø10 × 2 mm para que el M3×12 quede justo. Horquilla de la tapa **maciza** (sin ranura).
- Toda pieza nueva se revisa con intersección booleana contra el ensamble en 7 posiciones (0–60 mm cada 10). Barrido actual: solo `dedo_tope`↔`bloque_tope` en z40–60 (el par del tope de profundidad); otro par = choque real.
- Ninguna pieza de la V3 pasa de la cama de la Bambu Lab A2L.

## Buje del cautín (vigente)
- `cad/cautin/buje_cautin.py` → `entregables/06_Accesorio_Cautin/STL/P17C_buje_cautin_FINAL_opresores_M5.stl`.
- Abajo: mismo perfil que la P17 (Ø34, cono, cuello Ø28.4) → entra a la P16 **por abajo** y pasa el agujero Ø29. Nada sobresale de Ø28.4 arriba de la P16.
- Barreno de agarre Ø21.2 (`APRIETE = -0.2`), agarre 40 mm (`H_AGARRE`), tope inferior Ø17.5, paso Ø22.
- 3 opresores M5 a 120° (270°, 30°, 150°; ninguno apunta al deslizador), barreno Ø4.4, centro 25 mm arriba del tope.
- Una sola pieza (sin collarín ni ranuras: Charles las descartó).
