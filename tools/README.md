# Herramientas de datos

Scripts de una sola entrada para leer y preparar los datos de la prensa AXIS-60 sin abrir archivos a mano.

| Script | Qué hace |
|---|---|
| `datos.py` | `estado`, `piezas`, `interferencias`, `entregables`, `rutas`, `enlazar`, `catalogo`, `revisar` (todos con `--json`). `revisar` sale 1 si CLAUDE.md cita una ruta que no existe o el barrido tiene un choque fuera del par del tope |
| `mapa.py` | Genera `MAPA.md`; `mapa.py <carpeta>` detalle · `<archivo>` índice con líneas · `def <nombre>` · `usa <texto>` · `costo` (contexto fijo) |
