# Especificaciones y cálculos clave

Fuente entre corchetes: [MFR] fabricante, [CAD] modelo, [CALC] cálculo (memoria/reporte), [EST] estimado, [TEST] probado en pieza impresa. Nada está medido aún en el prototipo armado.

## Producto (V3)
| Dato | Valor | Fuente |
|---|---|---|
| Tamaño total | 240 × 280 × 354 mm con Dremel (base de referencia) | CAD |
| Masa total | ≈ 7 kg: base con cemento ≈ 5 kg, piezas impresas ≈ 0.94 kg, Dremel 0.59 kg, herrajes ≈ 0.6 kg | EST |
| Masa móvil | ≈ 972 g (9.5 N) | CAD |
| Herramienta | Dremel 8250, 12 V sin escobillas, 5 000–30 000 rpm, 590 g, 244 mm, portabrocas 3.2 mm; rosca de nariz 3/4"-12 | MFR |
| Carrera | 60 mm; tope de profundidad 0–48 mm; tope duro abajo a 60 mm | CAD |
| Garganta (eje a columna) | 105 mm | CAD |
| Nariz a base (arriba) | 62 mm | CAD |
| Transmisión | 2 piñones m 3, z 18, b 25, Ø paso 54; cremalleras de 11 dientes, L 111.7 mm | CAD |
| Avance | 169.6 mm por vuelta; carrera completa en 127° | CALC |
| Volante | 3 rayos, R 60; ventaja mecánica 2.22 | CALC |
| Fuerza máx. | 150 N en la perilla → 333 N en la broca | CALC |
| Guía | Riel MGN9 200 mm + carro MGN9H (M0Y 18.6 N·m) | MFR |
| Retorno | 2 resortes de extensión; objetivo ≥ 12 N arriba (peso + fricción ≈ 10.5 N) | CALC |
| Piezas impresas | 17 diseños (P01–P17), ≈ 0.94 kg de PLA, ≈ 38 h | EST |
| Tornillería | 63 tornillos M3–M5 ≤ 20 mm, 20 tuercas, 30 insertos M3, 9 T-nuts M5 | CAD |

## Cálculos (V3, PLA)
- Lewis: σ = Wt / (b·m·Y), Y(18) = 0.309, σ_adm PLA = 15 MPa → **14.4 MPa** con 150 N y un solo piñón cargando.
- Juego entre dientes: Δa = j / (2·tan α) = 0.34 mm → j ≈ 0.25 mm; CAD: 0.118 mm por flanco en toda la carrera.
- Eje hex ½" (Al 6061-T6, caso más débil), Von Mises σ′ = √(σ² + 3τ²) → n ≈ 7.
- Riel: 2–3 N·m en uso normal (n₀ 6–9); abuso de 300 N → 16.5 N·m (n₀ 1.13).
- Columna 2020: 50 N → σ 8.2 MPa, giro 0.12°; 300 N → σ 49 MPa (n ≈ 3).
- Inserto M3: 129 N por inserto en el caso de abuso contra ≈ 400 N supuestos (n ≈ 3).
- Volteo (catálogo): F = m·g·d / h con d = 120 mm, h = 300 mm → 8.2 N sin cemento (2.1 kg) y 27.9 N con cemento (7.1 kg).
- Resortes: k = 9.81 / (L2 − L1) con 1 L y 2 L de agua; Fi = 9.81 − k·(L1 − L0). **Pendiente medir.**

## V4 industrial (metal)
- Base de hierro gris ASTM A48 Cl. 30 (7 kg, mesa con 4 ranuras en T), cabezal Al A356-T6, engranes acero 1045 tallados, eje 4140 (Kt = 2 por el cuñero), baleros 6001-2RS, riel MGN12H (M0Y 36.3 N·m), volante de zamak, resorte espiral (fleje 10 × 0.6 mm, SAE 1095).
- Factores: diente n ≈ 3.9, contacto n_H ≈ 2.5, eje n ≈ 6.6, balero n₀ ≈ 3.7, riel n₀ 1.45 / 15, columna 17× más rígida.
- Costos de la presentación ($4 800 MXN por pieza, $245 k de herramentales, precio $8 990) son estimaciones de orden de magnitud, no cotizaciones.

## Diseño para inyección (catálogo, `cad/catalogo/molded.py`)
- P06 piñón (POM): corona 6 mm, alma 5 mm, cubo 5 mm, 6 nervaduras de 3 mm, raíz R 1.1, 3 entradas a 120°.
- P07 cremallera (POM): 3 bolsas traseras entre 4 bosses Ø7 (pared 1.5), 3 mm bajo la raíz, paredes transversales de 2 mm.
- P13 volante (PA6-GF30): rayos en U 16 × 10 con paredes de 3 mm y nervadura central de 1.8, cubo de 2 anillos + 6 nervaduras, cartelas, boss de perilla con tuerca M5 moldeada.
- P14 perilla (PP/ABS): hueca, pared 2.5, 4 nervaduras.
