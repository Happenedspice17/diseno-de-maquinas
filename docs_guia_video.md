# Prensa de precisión para Dremel — guía para hacer el video

Equipo 3 · Diseño de Máquinas · Universidad Panamericana
Integrantes: Ian Carlo Olivares Chávez · Carlos Emiliano Escamilla Garibay · Manuel Harari López

Este paquete tiene todo el material del proyecto. Esta guía dice qué historia contar, en qué orden y qué archivo usar en cada parte.

## La historia en una frase

Una prensa de banco que convierte un Dremel de mano en un taladro vertical de precisión. Evolucionó de un prototipo de palanca que falló (V2) a una versión impresa con doble piñón–cremallera (V3), y de ahí a una propuesta industrial en metal (V4). Al final se le agregó un accesorio para usar un cautín en lugar del Dremel.

## Orden sugerido de escenas

| # | Escena | Qué mostrar | Archivo |
|---|---|---|---|
| 1 | El problema | Un Dremel a mano no hace barrenos rectos ni repetibles | `07_Fotos_referencia/dremel_8250_real.jpg` |
| 2 | Concepto inicial (V1) | Primer concepto en CAD | `07_Fotos_referencia/concepto_previo_CAD.jpg` y la presentación |
| 3 | V2: palanca con ranura | Prototipo físico. Falló por juego y holgura en la ranura | `05_V2_Fotos/` |
| 4 | V3: rediseño | Doble piñón–cremallera, riel lineal, resortes de retorno, impreso en PLA | `03_V3_Prototipo/Renders/01` a `08` |
| 5 | V3 por dentro | Engranes, deslizador y montaje del Dremel 8250 | `03_V3_Prototipo/Renders/04_explosionado.png`, `05_corte_engrane.png`, `09_montaje_8250.png` |
| 6 | Ingeniería | Cálculos de engranes (Lewis), eje, baleros, riel y resortes | `03_V3_Prototipo/Memoria_calculo_V3_V4.pdf` |
| 7 | Documentación | Planos, manual de armado y lista de materiales | `Planos_V3_C2.pdf`, `Manual_armado_V3.pdf`, `BOM_Prensa_Dremel_C2.xlsx` |
| 8 | V4 industrial | Versión de venta en metal: base de hierro fundido, cabezal de aluminio, engranes de acero tallados | `04_V4_Industrial/Renders/v4_hero.png` y el resto |
| 9 | Accesorio cautín | Buje intercambiable para montar un cautín y usar la prensa para meter insertos térmicos | `06_Accesorio_Cautin/` |
| 10 | Cierre | Evolución V1→V4 y siguientes pasos | `01_Presentacion/` (diapositivas de cierre) |

## Datos clave para mencionar

**V3 (prototipo impreso)**
- Herramienta: Dremel 8250, sujeto con abrazadera (P16) y buje (P17) que copia su rosca de nariz 3/4"-12.
- Transmisión: dos piñones de módulo 3 y 18 dientes, con sus dos cremalleras, uno a cada lado.
- Guía: riel lineal HIWIN MGN9H; eje hexagonal de 1/2" con baleros bridados.
- Carrera: 60 mm. Regresa sola con resortes y tiene tope de profundidad ajustable.
- 17 piezas impresas en PLA. Se revisó por computadora que no hubiera choques en 7 posiciones de la carrera.

**V4 (industrial)**
- Base de hierro fundido, cabezal de aluminio fundido, engranes de acero 1045 tallados, eje de acero 4140, riel MGN12H.
- Factores de seguridad: diente 3.9, contacto 2.5, eje 6.6, balero 3.7, riel 15.

**Accesorio cautín (diciembre 2026)**
- Pieza P17-C: sustituye solo al buje del Dremel y usa la misma abrazadera P16.
- Sujeta el mango del cautín (probado con un 908S de 80 W) con 3 opresores M5 a 120°.
- Pensado para meter insertos térmicos siempre derechos y a la misma profundidad.
- Iteraciones: primero un soporte completo, luego una pinza con collarín y al final el buje de una pieza con opresores.
- Los renders muestran una versión con 20 mm de agarre. La pieza final mide 40 mm de agarre (77.5 mm en total).

## Notas para quien edita

- La presentación (`01_Presentacion`) ya trae el guion por diapositiva en las notas del orador.
- Las cifras de costo de la V4 que están en la presentación son estimaciones de orden de magnitud, no cotizaciones.
- Hay fotos reales de la V2 y del buje del cautín. De la V3 completa solo hay renders.
