# Prensa de precisión para Dremel — Equipo 3

Prensa de banco que convierte un Dremel 8250 en taladro vertical: doble piñón–cremallera, riel lineal MGN9H, eje hex ½", carrera de 60 mm, tope de profundidad y base rellena de cemento. Proyecto de Diseño de Máquinas (Universidad Panamericana, otoño 2026).

Integrantes: Ian Carlo Olivares Chávez · Carlos Emiliano Escamilla Garibay · Manuel Harari López

## Empieza aquí
1. `CLAUDE.md` — contexto, coordenadas, reglas de diseño y rutas.
2. `docs/ESPECIFICACIONES.md` — números y cálculos clave.
3. `docs/HISTORIA.md` — por qué cada decisión.
4. `docs/PENDIENTES.md` — lo que falta.
5. `docs_guia_video.md` — guion sugerido para el video.

## Entregables listos (`entregables/`)
| Carpeta | Contenido |
|---|---|
| `01_Presentacion` | Evolución V1→V4 (PPTX y PDF) |
| `02_Reporte_Avance3` | Reporte de avance 3 (DOCX y PDF) |
| `03_V3_Prototipo` | Planos (15 hojas), manual de armado, memoria de cálculo V3+V4, BOM, STEP, 17 STL, renders, CAD |
| `04_V4_Industrial` | STEP, renders y CAD de la versión en metal |
| `05_V2_Fotos` | Fotos del prototipo V2 |
| `06_Accesorio_Cautin` | Buje del cautín vigente, P16, versiones descartadas y renders |
| `07_Catalogo` | **Catálogo técnico final AXIS-60** (PDF, inglés, 6 páginas) · versión anterior en `version_anterior/` |
| `STEP_engrane_cremallera` | STEP del piñón y la cremallera |

## Catálogo AXIS-60 (`catalog/`)
Generador HTML → PDF con Chrome/Edge headless; solo necesita `pillow`.
```bash
python catalog/build_catalog.py   # -> entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf
```
- **Mediciones:** llena el diccionario `MEASURED` al inicio del script (peso total, carrera, juego, fuerza del resorte…). Cada valor medido cambia solo su etiqueta a *Measured* (verde) en las tablas.
- **Fotos reales:** pon `hero.jpg` (prensa completa), `operation.jpg` (taladrando) y `base.jpg` (base con cemento) en `catalog/photos/`; reemplazan a los renders en esas posiciones.
- Las anotaciones (flechas y etiquetas) se dibujan en SVG sobre las imágenes de `catalog/img/`, con coordenadas en píxeles en cada `callouts(...)`.

## Regenerar
```bash
pip install cadquery trimesh manifold3d numpy pillow reportlab python-docx openpyxl playwright
cd render && npm install && cd ..
# ajusta las rutas absolutas primero (ver CLAUDE.md)
python cad/v3/prensa_c2.py out/        # modelo V3
python cad/v3/export.py                 # STL en orientación de impresión
python cad/v3/sweep.py                  # interferencias en 7 posiciones
python cad/cautin/buje_cautin.py 21.0 buje.stl
python cad/catalogo/molded.py && python cad/catalogo/renders.py && python cad/catalogo/build_catalog.py
```
