# Arquitectura del pipeline

## Principios

- **Portabilidad:** rutas relativas y configuración externa en YAML.
- **Separación de responsabilidades:** ingesta, OCR, extracción, calidad, orquestación, almacenamiento y monitoreo.
- **Fallo por documento:** un archivo malo no detiene el lote.
- **Idempotencia:** SHA-256 y registro de estados finales.
- **Trazabilidad sin exposición:** se registran conteos, estados y tiempos, no valores de campos.
- **Determinismo primero:** reglas y rótulos antes de NER/LLM.

## Contrato de etapas

```text
ruta -> control -> ingesta -> OCR -> PLN -> calidad -> persistencia -> monitoreo
```

- `control`: firma real, extensión, apertura y cuarentena.
- `ingesta`: representación común por formato y campos rotulados.
- `ocr`: tres candidatos (página, bloque y umbral adaptativo); se elige por completitud, señales y confianza.
- `pln`: reglas deterministas; spaCy es respaldo opcional.
- `persistencia`: tablas `documentos`, `campos`, `registro` y `corridas`.
- `exactitud`: compara tipos y valores normalizados con el golden set.

## Decisiones de integración

El repositorio original mezclaba código que importaba `pipeline_sbs` con clases copiadas parcialmente dentro de `mi_pipeline`. La integración dejó un solo paquete autocontenido, incorporó los módulos de error/extracción/normalización necesarios y eliminó la dependencia externa no publicable.

`mi_pipeline.pipeline` conserva la API de sesiones anteriores; `mi_pipeline.orquestacion` es la vía recomendada para lotes. El LLM no se ejecuta en el flujo B, pero sus módulos y pruebas permanecen para conservar el trabajo válido del curso.

## Configuración

`mi_pipeline/config/pipeline.yaml` contiene parámetros técnicos, nunca secretos. Los cambios de salida se aplican con `--salida`; Tesseract se resuelve por `TESSERACT_CMD`, PATH o instalación estándar de Windows.
