# Informe de integración y validación

Fecha de validación: 28/11/2026. Alcance: documentos ficticios del flujo B.

## Fuentes revisadas

- Cuatro guías por función de la sesión 9.
- Los cuatro paquetes de insumos del curso.
- Proyecto de clase y referencias S06/S07/S09.
- Contenido previo de `Trabajo Final/Grupo-2`.

## Hallazgos corregidos

1. El repositorio del equipo contenía principalmente integración/orquestación y una copia parcial de ingesta; faltaban OCR, extracción, clasificación, LLM, calidad, almacenamiento, monitoreo y gran parte de las pruebas.
2. `orquestacion.etapas` apuntaba a `mi_pipeline.ingesta`, pero `cargador.py` seguía importando `pipeline_sbs`; además faltaban `errores.py` y `extractores.py`.
3. `pyproject.toml` exigía `pipeline_sbs>=0.6`, dependencia del entorno del profesor que no forma parte de una instalación portable.
4. Faltaban `monitoreo`, `calidad/regresion.py` y la medición de exactitud S09.
5. Las guías asumían `C:\curso`; el proyecto no tenía una guía para la ruta real del usuario.
6. El OCR fijo (`psm=6`) degradaba varios oficios con sellos o distribución irregular.
7. Faltaba extracción determinista de emisor, plazo, firmante y cargo de los oficios.
8. El README era insuficiente y existían afirmaciones incompatibles con una instalación reproducible.

## Solución aplicada

- Integración autocontenida del paquete completo, conservando los archivos válidos del equipo.
- Importaciones relativas y módulos locales de ingesta.
- Rutas relativas, scripts PowerShell y detección de Tesseract.
- OCR adaptativo con tres candidatos y selección por completitud/señales/confianza.
- Normalización de número de oficio y limpieza de rótulos.
- Reglas estructurales para oficios sin depender de spaCy.
- Registro enmascarado y cálculo de métricas en Python sobre JSONL.
- Documentación de arquitectura, instalación, ejecución y acta.

## Resultado de pruebas

```text
138 passed, 4 skipped
```

Omisiones esperadas: dos pruebas de Ollama/modelo local y dos del corpus complementario `02_Datos_Practica`, ausente de este repositorio.

## Resultado end-to-end

```text
Documentos:              20
Procesados OK:           20
Cuarentena:               0
Duplicados:               0
Errores:                  0
Campos evaluados:       200
Campos correctos:       199
Exactitud global:      99,5 %
Revisión humana:          1 (OFI-0016, asunto)
```

Por campo: 100 % en cargo, emisor, entidad, fecha, firmante, número de oficio, plazo, referencia y RUC; 95 % en asunto. El caso no leído se conserva vacío y se deriva a revisión, en vez de inventarse.

## Nota del entorno de validación

El contenedor de validación no ofrecía el wheel de DuckDB en su índice restringido. Se ejecutó el respaldo offline para comprobar todo el flujo y las pruebas. En Windows, `configurar_windows.ps1` instala la dependencia real declarada en `pyproject.toml`, que genera DuckDB y Parquet nativos.


## Preparación para laptop personal

- Metadatos actualizados a `mi_pipeline 1.0.0`.
- Python soportado: 3.10 a 3.13; recomendado 3.12.
- Dependencias reemplazadas por rangos compatibles con límites de versión mayor.
- Instalador automático con autodetección de Python y Tesseract.
- Diagnóstico ejecutable sin procesar documentos.
- Lanzadores `.cmd` compatibles con Windows PowerShell y sin cambio permanente de ExecutionPolicy.
- Guía autosuficiente, matriz de compatibilidad, solución de problemas y cuatro guías por rol.
- Se preservó byte por byte la corrección del usuario en `scripts/probar_e2e.ps1` (SHA-256 `a77fee93122c607775fe70426c3395dfc336058bfa26d11743194fab2b15b605`).

## Revalidación final de esta edición

```text
Pruebas:                 138 aprobadas, 4 omitidas opcionales
Rueda:                   mi_pipeline-1.0.0-py3-none-any.whl
Sintaxis mínima:         Python 3.10, sin errores
Documentos:              20
Procesados OK:           20
Errores/cuarentena:      0 / 0
Campos correctos:        199 de 200
Exactitud:               99,5 %
Revisión humana:         1 documento
```
