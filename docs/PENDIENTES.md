# Pendientes

## Catálogo (entrega final, PDF en Blackboard)
- [ ] Meter fotos reales de la V3 armada, de detalles y en operación. La rúbrica exige fotos del prototipo; hoy solo hay renders y la foto del buje del cautín. Charles tiene videos: sacar cuadros nítidos.
- [ ] Medidas y peso reales de la base con cemento. Hoy: footprint de la base de referencia (240 × 280) y 5 kg estimados por el equipo.
  - **Inconsistencia:** la base del CAD (`cad/referencia/06_base_referencia.stl`) es una placa sólida de 240 × 280 × 18 mm (1 136 cm³). Llena de mortero (≈ 2.1 g/cm³) daría ≈ 2.4 kg, no 5 kg. Pesar la base real y corregir `MEASURED["base_mass"]` en `catalog/build_catalog.py`.
- [ ] Cambiar a "Measured" lo que se mida: carrera, juego entre dientes (lainas), k de los resortes, fuerza de retorno, escuadra del husillo, prueba de 20 ciclos, peso total.
- [ ] Confirmar o cambiar el nombre comercial "AXIS-60" y el logo "E3".
- [ ] Opcional: prueba de golpe para el amortiguamiento de la base.

## Prototipo
- [ ] Medir k de los resortes con 1 L y 2 L de agua y actualizar la tabla de resortes.
- [ ] Documentar cómo se engancha ahora el resorte (la horquilla quedó maciza).
- [ ] Llenar la tabla de verificación (sección 7 del reporte) con mediciones.

## Accesorio cautín
- [ ] Confirmar el ajuste final del buje con opresores M5 (barreno Ø4.4).
- [ ] Si la rosca en PLA se barre: barrenos Ø4.6 y tornillo autorroscante M5.

## Repo
- [ ] Reemplazar las rutas absolutas `/home/claude/...` por una variable `ROOT` (ver CLAUDE.md).
- [ ] `npm install` en `render/` (three@0.160) y verificar el render headless.
