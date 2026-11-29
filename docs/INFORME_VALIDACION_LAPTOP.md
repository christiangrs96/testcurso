# Certificado de validación — edición laptop personal

Fecha: 28/11/2026. Versión: `mi_pipeline 1.0.0`.

## Controles superados

- 93 archivos Python analizados con la gramática de Python 3.10: 0 errores.
- Rueda construida sin dependencias descargadas: `mi_pipeline-1.0.0-py3-none-any.whl`.
- La rueda declara `Requires-Python: >=3.10,<3.14`, incluye código/configuración y excluye pruebas.
- 138 pruebas aprobadas; 4 omitidas por Ollama/modelos y corpus complementario opcionales.
- E2E real con los 20 PDF: 20 OK, 0 errores, 199/200 campos (99,5 %), una revisión humana.
- Script del usuario `scripts/probar_e2e.ps1` preservado exactamente.
- Instaladores y lanzadores nuevos en ASCII/CRLF para Windows PowerShell.
- No se incluye `.venv`; debe crearse en cada laptop.

## Limitación del entorno de validación

El contenedor no ofreció el wheel de DuckDB en su índice restringido y utilizó el respaldo offline interno para el E2E. La rueda y los metadatos sí declaran DuckDB real (`>=1,<2`); `configurar_windows.ps1` lo instala desde PyPI en una laptop con Internet y ejecuta `pip check` antes de aceptar la instalación.
