# Rol 3 — Calidad y pruebas

## Objetivo

Demostrar con pruebas y golden set que la integración es correcta, medir exactitud por campo y convertir incertidumbre en revisión humana explícita.

## Responsabilidades

- Mantener `calidad/`, `tests/` y `exactitud_equipo.py`.
- Probar configuración, ingesta, OCR, extracción, almacenamiento, monitoreo, seguridad y CLI.
- Comparar 20 salidas contra 20 respuestas.
- Publicar exactitud por campo y cola de revisión.
- Investigar regresiones, no ajustar respuestas para que coincidan con el código.
- Documentar omisiones legítimas de componentes opcionales.

## Archivos propios

```text
mi_pipeline/calidad/
mi_pipeline/tests/
resultados/exactitud_por_campo.csv
resultados/revision_humana.csv
```

## Entradas

- `resultados/json` o `resultados.duckdb` del líder.
- `insumos/respuestas` como golden set inmutable.
- Umbrales de calidad del YAML.

## Salidas

- Resultado de pytest.
- `exactitud_por_campo.csv`.
- `revision_humana.csv`.
- Resumen: documentos, campos esperados/correctos, exactitud y faltantes.

## Comandos

```powershell
.\.venv\Scripts\python.exe -m pytest mi_pipeline\tests -q
.\.venv\Scripts\python.exe -m mi_pipeline.calidad.exactitud_equipo --salida resultados --solo-json
.\.venv\Scripts\python.exe -m mi_pipeline.calidad.exactitud_equipo --salida resultados --respuestas insumos\respuestas
Import-Csv resultados\exactitud_por_campo.csv | Sort-Object {[double]$_.exactitud}
Import-Csv resultados\revision_humana.csv
```

## Pruebas obligatorias

- Conteo 20/20.
- Integridad de JSON y tipos numéricos/fechas.
- Exactitud estricta por campo.
- CLI y E2E.
- Idempotencia y duplicados.
- Registro sin datos sensibles.
- Rueda/paquete instalable.

## Criterios de aceptación

- Cero pruebas aplicables fallidas.
- Omisiones explicadas (Ollama/corpus adicional) y nunca ocultadas.
- Exactitud global >= 95 %.
- Cada documento incompleto aparece en revisión humana.
- Las respuestas correctas no fueron modificadas.
- Informe reproducible con comandos y versión de entorno.
