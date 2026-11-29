# Guía de ejecución y pruebas

## Validación completa recomendada

```powershell
.\scripts\probar_e2e.ps1 -Limpiar
```

La validación falla si no encuentra 20 documentos y 20 respuestas, si alguna prueba falla, si el comando del pipeline devuelve error o si la exactitud global queda por debajo de 95 %.

## Ejecución manual

```powershell
.\.venv\Scripts\python.exe -m pytest mi_pipeline/tests -q
.\.venv\Scripts\python.exe -m mi_pipeline `
  --entrada insumos/documentos `
  --salida resultados `
  --modo secuencial
.\.venv\Scripts\python.exe -m mi_pipeline.calidad.exactitud_equipo `
  --salida resultados `
  --respuestas insumos/respuestas
```

Usa `--modo procesos --trabajadores 4` para acelerar cuando el equipo esté estable. El modo secuencial es la referencia determinista para depuración y para carpetas sincronizadas por OneDrive.

## Criterios de aceptación

- 20 archivos de entrada y 20 respuestas.
- 20 estados finales en el registro.
- 0 errores de proceso.
- Un JSON por documento.
- `reporte.html` y `registro.jsonl` presentes.
- `exactitud_por_campo.csv` y `revision_humana.csv` presentes.
- Exactitud global mínima: 95 %.
- Ningún valor personal ficticio sin enmascarar en el registro.

## Pruebas omitidas

Las pruebas de Ollama se omiten automáticamente cuando el servidor/modelo local no está disponible. Las pruebas de regresión sobre `02_Datos_Practica` se omiten cuando ese corpus complementario no forma parte del repositorio. Estas omisiones no afectan el flujo B oficial, que no requiere LLM.

## Idempotencia

Repetir contra la misma base marca los contenidos ya procesados como saltados. Para una corrida limpia elimina `resultados` o usa `-Limpiar` en el script. Nunca elimines `insumos`.

## Lectura de resultados

- `estado=ok`: el documento completó el flujo.
- `revision_humana=true`: un campo quedó vacío o necesita confirmación.
- `exactitud_por_campo.csv`: precisión estricta por campo contra el golden set.
- `revision_humana.csv`: cola de trabajo manual; no es un error del lote.
- `registro.jsonl`: eventos técnicos enmascarados, sin los valores de los campos.
