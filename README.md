<p align="center">
  <img src="docs/img/banner.png" alt="AXIS-60 — Precision bench drill press for rotary tools" width="100%">
</p>

<h1 align="center">AXIS-60 · Prensa de precisión para Dremel</h1>

<p align="center">
  <b>Equipo 3 · Diseño de Máquinas · Universidad Panamericana · Otoño 2026</b><br>
  Ian Carlo Olivares Chávez · Carlos Emiliano Escamilla Garibay · Manuel Harari López
</p>

<p align="center">
  <a href="entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf"><img src="https://img.shields.io/badge/📘_Catálogo_técnico-PDF-ee6a1f?style=for-the-badge" alt="Catálogo técnico PDF"></a>
  <a href="entregables/03_V3_Prototipo/Planos_V3_C2.pdf"><img src="https://img.shields.io/badge/📐_Planos-15_hojas-16191d?style=for-the-badge" alt="Planos"></a>
  <a href="entregables/03_V3_Prototipo/Memoria_calculo_V3_V4.pdf"><img src="https://img.shields.io/badge/🧮_Memoria_de_cálculo-PDF-16191d?style=for-the-badge" alt="Memoria de cálculo"></a>
  <a href="entregables/03_V3_Prototipo/Manual_armado_V3.pdf"><img src="https://img.shields.io/badge/🔧_Manual_de_armado-PDF-16191d?style=for-the-badge" alt="Manual de armado"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/CAD-CadQuery-2b6cb0" alt="CadQuery">
  <img src="https://img.shields.io/badge/impresión-PLA_·_Bambu_Lab_A2L-3c8d2f" alt="PLA">
  <img src="https://img.shields.io/badge/herramienta-Dremel_8250-c53030" alt="Dremel 8250">
  <img src="https://img.shields.io/badge/estado-V3_prototipo_·_V4_en_CAD-ee6a1f" alt="Estado">
</p>

---

Prensa de banco que convierte un **Dremel 8250** en un taladro vertical de verdad. El carro corre **60 mm sobre un riel de bolas MGN9H**, lo mueve un **doble piñón–cremallera** con volante de R60 y tiene un **tope de profundidad** para repetir la misma profundidad barreno tras barreno. La base va rellena de cemento para darle masa y estabilidad.

## 📘 Catálogo técnico final

> **[`entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf`](entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf)** — 6 páginas en inglés, según la rúbrica del proyecto final.

<table>
  <tr>
    <td align="center"><a href="entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf"><img src="docs/img/page1.png" width="150"></a><br><sub>1 · Producto</sub></td>
    <td align="center"><a href="entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf"><img src="docs/img/page2.png" width="150"></a><br><sub>2 · Especificaciones</sub></td>
    <td align="center"><a href="entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf"><img src="docs/img/page3.png" width="150"></a><br><sub>3 · Mecanismo</sub></td>
    <td align="center"><a href="entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf"><img src="docs/img/page4.png" width="150"></a><br><sub>4 · Diseño para inyección</sub></td>
    <td align="center"><a href="entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf"><img src="docs/img/page5.png" width="150"></a><br><sub>5 · Base y DFM/DFA</sub></td>
    <td align="center"><a href="entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf"><img src="docs/img/page6.png" width="150"></a><br><sub>6 · Desempeño</sub></td>
  </tr>
</table>

## ⚙️ Números clave

| | Valor | Origen |
|---|---|---|
| Carrera | **60 mm** | CAD |
| Avance por vuelta del volante | **169.6 mm** → la carrera completa en **127°** | Cálculo |
| Ventaja mecánica | **2.22×** → 150 N en la perilla ≈ **333 N** en la broca | Cálculo |
| Tope de profundidad | **0–48 mm** | CAD |
| Guía | Riel de bolas **MGN9H** | Fabricante |
| Eje | Hexagonal **½"** · factor de seguridad ≈ 7 | Cálculo |
| Esfuerzo en el diente (Lewis) | **14.4 MPa** contra 15 MPa admisibles en PLA | Cálculo |
| Envolvente | **240 × 280 × 354 mm** · garganta de 105 mm | CAD |
| Fuerza de volteo | +3.9 N por cada kg de relleno en la base | Cálculo |

> Los valores marcados *Cálculo* o *CAD* pasan a *Medido* en el catálogo en cuanto se llenen en `MEASURED` (ver [cómo regenerar](#-regenerar)).

## 🧭 Evolución V1 → V4

<table>
  <tr>
    <td align="center" width="25%"><img src="docs/img/v1.png" width="190"><br><b>V1</b> · Concepto<br><sub>Solo CAD</sub></td>
    <td align="center" width="25%"><img src="docs/img/v2.png" width="190"><br><b>V2</b> · Palanca con rodillos<br><sub>Impresa · falló</sub></td>
    <td align="center" width="25%"><img src="docs/img/v3.png" width="190"><br><b>V3</b> · Doble piñón–cremallera<br><sub><b>Prototipo actual</b> · PLA</sub></td>
    <td align="center" width="25%"><img src="docs/img/v4.png" width="190"><br><b>V4</b> · Industrial en metal<br><sub>CAD · hierro fundido y Al</sub></td>
  </tr>
</table>

| Versión | Qué cambió | Por qué |
|---|---|---|
| **V1** | Primer concepto | Explorar la arquitectura |
| **V2** | Palanca con ranura y rodillos, Dremel 3300 | Faltaron barrenos y anclajes de resortes; la ranura quedó débil |
| **V3** | Doble piñón–cremallera, eje hex ½", riel MGN9H, Dremel 8250 | Carrera guiada sin juego y fuerza constante en toda la carrera |
| **V4** | Base de hierro fundido, cabezal de Al fundido, engranes de 1045 tallados | Versión para producción en serie |

La historia completa de cada decisión está en [`docs/HISTORIA.md`](docs/HISTORIA.md).

## 🔩 Detalles

<table>
  <tr>
    <td align="center" width="25%"><img src="docs/img/mecanismo.png" width="190"><br><sub>Mecanismo en corte</sub></td>
    <td align="center" width="25%"><img src="docs/img/explosionado.png" width="190"><br><sub>Explosionado</sub></td>
    <td align="center" width="25%"><img src="docs/img/engrane.png" width="190"><br><sub>Piñón Z18 m3 con nervaduras</sub></td>
    <td align="center" width="25%"><img src="docs/img/cautin.png" width="190"><br><sub>Accesorio: buje para cautín</sub></td>
  </tr>
</table>

## 📦 Entregables

| Carpeta | Contenido |
|---|---|
| [`01_Presentacion`](entregables/01_Presentacion) | Evolución V1→V4 (PPTX y PDF) |
| [`02_Reporte_Avance3`](entregables/02_Reporte_Avance3) | Reporte de avance 3 (DOCX y PDF) |
| [`03_V3_Prototipo`](entregables/03_V3_Prototipo) | Planos (15 hojas), manual de armado, memoria de cálculo, BOM, STEP, 17 STL y renders |
| [`04_V4_Industrial`](entregables/04_V4_Industrial) | STEP, renders y CAD de la versión en metal |
| [`05_V2_Fotos`](entregables/05_V2_Fotos) | Fotos del prototipo V2 |
| [`06_Accesorio_Cautin`](entregables/06_Accesorio_Cautin) | Buje del cautín (STL final), versiones descartadas y renders |
| [`07_Catalogo`](entregables/07_Catalogo) | **Catálogo técnico final AXIS-60**; la versión anterior está en `version_anterior/` |
| [`STEP_engrane_cremallera`](entregables/STEP_engrane_cremallera) | STEP del piñón y de la cremallera |

## 🗂️ Estructura del repo

```
cad/            modelos CadQuery: v3/ (prototipo), v4/ (metal), cautin/, catalogo/, referencia/
catalog/        generador del catálogo AXIS-60 (HTML → PDF), img/ y photos/
docs/           ESPECIFICACIONES · HISTORIA · PENDIENTES · GUIA_VIDEO
docs_fuente/    generadores del reporte, memoria, BOM, presentación y manual
entregables/    todo lo que se entrega, ya generado
insumos/        fotos reales y rúbricas del curso
render/         visor three.js para los renders
```

Para entender el proyecto, empieza por [`docs/ESPECIFICACIONES.md`](docs/ESPECIFICACIONES.md), sigue con [`docs/HISTORIA.md`](docs/HISTORIA.md) y termina con [`docs/PENDIENTES.md`](docs/PENDIENTES.md). Las coordenadas y las reglas de diseño están en [`CLAUDE.md`](CLAUDE.md).

## 🔁 Regenerar

**Catálogo.** Se genera con Chrome o Edge en modo headless y solo necesita `pillow`:

```bash
python catalog/build_catalog.py   # → entregables/07_Catalogo/AXIS-60_Technical_Catalog_Team3.pdf
```

- **Mediciones:** se llenan en el diccionario `MEASURED`, al inicio del script (peso total, carrera, juego, fuerza del resorte…). Cada valor medido cambia su etiqueta a *Measured*.
- **Fotos reales:** pon `hero.jpg`, `operation.jpg` y `base.jpg` en `catalog/photos/`. Reemplazan a los renders en esas posiciones.

**Modelo CAD y documentos:**

```bash
pip install cadquery trimesh manifold3d numpy pillow reportlab python-docx openpyxl playwright
cd render && npm install && cd ..
# antes, ajusta las rutas absolutas (ver CLAUDE.md)
python cad/v3/prensa_c2.py out/        # modelo V3
python cad/v3/export.py                 # STL en orientación de impresión
python cad/v3/sweep.py                  # interferencias en 7 posiciones
python cad/cautin/buje_cautin.py 21.0 buje.stl
```

## 🚧 Pendientes

- Fotos del prototipo V3 armado y funcionando.
- Mediciones reales: peso total, peso de la base, carrera, juego y fuerza del resorte.
- Aclarar la masa de la base: la placa del CAD (18 mm) cabe ≈ 2.4 kg de mortero, no 5 kg.

Detalle en [`docs/PENDIENTES.md`](docs/PENDIENTES.md).
