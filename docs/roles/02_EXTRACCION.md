# Rol 2 — Extracción documental

## Objetivo

Convertir cada documento ficticio en texto y campos normalizados mediante ingesta, OCR y reglas, sin inventar valores.

## Responsabilidades

- Mantener lectores y validadores por formato.
- Detectar firma real, extensión falsa, vacío, cifrado o daño.
- Renderizar y preprocesar imágenes/PDF.
- Ejecutar Tesseract y conservar campos fiables de etapas anteriores.
- Mantener reglas, normalización, clasificación y respaldos opcionales.
- Enviar campos no fiables a revisión humana.

## Archivos propios

```text
mi_pipeline/ingesta/
mi_pipeline/ocr/
mi_pipeline/extraccion/
mi_pipeline/clasificacion/
mi_pipeline/llm/              (opcional en flujo B)
mi_pipeline/preprocesamiento/
```

## Entradas

- Archivos de `insumos/documentos`.
- Configuración OCR/extracción de `pipeline.yaml`.
- Esquemas de `mi_pipeline/llm/esquemas.py`.

## Salidas

Por documento: `archivo`, `tipo`, `estado`, `formato`, `sha256`, texto, campos, fases, tiempos, campos para revisar y causas. En el lote final se materializan en DuckDB y JSON.

## Comandos

```powershell
.\.venv\Scripts\python.exe -m pytest `
  mi_pipeline\tests\test_leer_documento.py `
  mi_pipeline\tests\test_preprocesar.py `
  mi_pipeline\tests\test_renderizar.py `
  mi_pipeline\tests\test_reglas.py `
  mi_pipeline\tests\test_hibrido.py -q

.\.venv\Scripts\python.exe -m mi_pipeline `
  --entrada insumos\documentos `
  --salida resultados_extraccion `
  --modo secuencial
```

## Diagnóstico del rol

- `tesseract --version` y `--list-langs` responden.
- 20 PDF conservan su hash y tamaño.
- Un archivo defectuoso se aparta sin detener el lote.
- OCR no reemplaza un campo que ya era firme.
- Un campo ausente queda `null`, nunca inventado.

## Criterios de aceptación

- Pruebas del rol en verde.
- 20 documentos atendidos, sin modificar originales.
- Motivos de cuarentena tipificados.
- Campos normalizados según esquema.
- El flujo funciona sin Ollama y sin GPU.
- Cambios de extracción elevan o mantienen exactitud; cualquier regresión se documenta.
