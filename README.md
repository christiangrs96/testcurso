# Grupo-2 — Pipeline de extracción documental

Proyecto académico integrado para procesar los **20 oficios ficticios del flujo B** mediante control de ingesta, OCR, extracción, calidad, almacenamiento y monitoreo. No depende de `C:\curso`, de la VM del profesor, de una ruta personal, de GPU ni de servicios de IA en la nube.

## Instalación recomendada en una laptop personal

Compatibilidad: **Python 3.10 a 3.13**; se recomienda Python 3.12 de 64 bits. Las dependencias usan rangos compatibles y `pip` elige ruedas disponibles para el intérprete.

```powershell
# Desde la raíz del repositorio
.\instalar_laptop.cmd
.\diagnosticar.cmd
.\probar_e2e.cmd -Limpiar
```

El último comando conserva y usa la corrección realizada por el usuario en `scripts\probar_e2e.ps1`.

Guía completa: [docs/GUIA_LAPTOP_PERSONAL.md](docs/GUIA_LAPTOP_PERSONAL.md).

## Resultado de referencia validado

- 20/20 documentos procesados.
- 0 errores, 0 cuarentena y 0 duplicados.
- 199/200 campos correctos: **99,5 %**.
- 1 documento enviado correctamente a revisión humana.
- Suite completa: **138 pruebas aprobadas** tras incorporar las pruebas del diagnóstico; las omisiones opcionales dependen de Ollama/modelos y del corpus complementario no incluido.

Los números deben volver a calcularse en la laptop; no se deben copiar resultados antiguos para simular una ejecución.

## Documentación

### Operación

- [Instalación completa en laptop personal](docs/GUIA_LAPTOP_PERSONAL.md)
- [Solución de problemas](docs/SOLUCION_PROBLEMAS.md)
- [Matriz de compatibilidad](docs/MATRIZ_COMPATIBILIDAD.md)
- [Arquitectura](docs/ARQUITECTURA.md)
- [Ejecución y pruebas](docs/GUIA_EJECUCION_Y_PRUEBAS.md)
- [Informe de validación](docs/INFORME_VALIDACION.md)

### Guías por rol

1. [Líder e integración](docs/roles/01_LIDER_INTEGRACION.md)
2. [Extracción documental](docs/roles/02_EXTRACCION.md)
3. [Calidad y pruebas](docs/roles/03_CALIDAD.md)
4. [Documentación y presentación](docs/roles/04_DOCUMENTACION_PRESENTACION.md)

Estos cuatro roles corresponden a las guías originales del profesor: líder, extracción, calidad y documentación/presentación.

## Estructura

```text
Grupo-2/
├── instalar_laptop.cmd       # instalación sin cambiar ExecutionPolicy
├── diagnosticar.cmd          # diagnóstico que no procesa documentos
├── probar_e2e.cmd            # validación integral
├── insumos/
│   ├── documentos/           # 20 PDF ficticios
│   └── respuestas/           # golden set, 20 JSON
├── mi_pipeline/
│   ├── ingesta/              # firma, validación, lectura, cuarentena
│   ├── ocr/                  # Tesseract y preprocesamiento adaptativo
│   ├── extraccion/           # reglas y extracción híbrida
│   ├── clasificacion/        # clasificación clásica
│   ├── calidad/              # métricas y exactitud
│   ├── orquestacion/         # etapas, lote, reintentos, idempotencia
│   ├── almacenamiento/       # DuckDB, Parquet, JSON y HTML
│   ├── monitoreo/            # registro enmascarado y alertas
│   ├── diagnostico.py        # comprobación del entorno
│   └── tests/
├── scripts/
├── docs/
├── documentacion/
└── pyproject.toml
```

## Comandos manuales

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest mi_pipeline\tests -q
.\.venv\Scripts\python.exe -m mi_pipeline --entrada insumos\documentos --salida resultados --modo secuencial
.\.venv\Scripts\python.exe -m mi_pipeline.calidad.exactitud_equipo --salida resultados --respuestas insumos\respuestas
```

## Dependencias opcionales

El flujo B no necesita Ollama, Transformers, PyTorch ni GPU. Solo instálelos para repetir sesiones opcionales:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\configurar_windows.ps1 -ConLLM
powershell -ExecutionPolicy Bypass -File scripts\configurar_windows.ps1 -ConTransformers
```

## Reglas de seguridad y Git

- Trabajar únicamente con documentos ficticios del curso.
- Nunca copiar información corporativa a la laptop personal.
- No subir `.venv`, `*.duckdb`, Parquet, modelos, secretos, cachés ni resultados temporales.
- No modificar `insumos/respuestas` para elevar la métrica.
- Ejecutar `git status` antes de cada commit.
- Completar `documentacion/ACTA_EQUIPO.docx` con nombres y PR reales; no inventarlos.
