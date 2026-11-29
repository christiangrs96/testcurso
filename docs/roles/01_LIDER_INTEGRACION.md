# Rol 1 — Líder e integración

## Objetivo

Integrar las contribuciones, proteger `main`, configurar el repositorio, ejecutar el flujo completo y entregar una versión trazable. Es el único rol que da por aceptada la integración final.

## Responsabilidades

- Verificar 20 documentos y 20 respuestas antes de abrir ramas.
- Mantener `pyproject.toml`, `mi_pipeline/__init__.py`, `__main__.py`, `pipeline.py`, `orquestacion/` y `config/`.
- Revisar que no existan rutas `C:\curso`, rutas personales ni secretos.
- Coordinar ramas/PR de extracción, calidad y documentación.
- Resolver incompatibilidades sin borrar trabajo válido.
- Ejecutar pruebas de todo el equipo y el E2E limpio.
- Etiquetar la versión final y completar el acta con PR y responsables.

## Archivos propios

```text
pyproject.toml
mi_pipeline/__init__.py
mi_pipeline/__main__.py
mi_pipeline/pipeline.py
mi_pipeline/orquestacion/
mi_pipeline/config/
scripts/configurar_windows.ps1
scripts/probar_e2e.ps1        (conservar corrección del usuario)
README.md
```

## Entradas

- PR o ramas de los otros tres roles.
- `insumos/documentos` y `insumos/respuestas`.
- `mi_pipeline/config/pipeline.yaml`.

## Salidas

- Rama `main` integrada.
- `resultados/json` (20 archivos), reporte, registro y CSV de calidad.
- Acta completada, etiqueta y release/ZIP sin `.venv` ni resultados pesados.

## Comandos

```powershell
.\diagnosticar.cmd
git status
git pull --ff-only
.\probar_e2e.cmd -Limpiar
git status
git tag -a v1.0.0 -m "Entrega Grupo 2 validada"
```

Para revisar ausencia de rutas locales:

```powershell
Get-ChildItem -Recurse -File | Where-Object { $_.Extension -in '.py','.yaml','.toml','.ps1' } |
  Select-String -Pattern 'C:\\curso|/home/|Users\\'
```

## Pruebas obligatorias

- Suite completa sin fallos.
- Diagnóstico sin `[ERROR]`.
- E2E con 20 OK, 0 errores y exactitud >= 95 %.
- Repetición limpia con `-Limpiar`.
- `git status` no contiene `.venv`, DuckDB, Parquet, claves ni cachés.

## Criterios de aceptación

- Cada PR identifica carpetas y pruebas del rol.
- El proyecto se instala en una laptop limpia con Python 3.10-3.13.
- Ninguna dependencia exige `pipeline_sbs` ni el equipo del profesor.
- La entrada solo se lee; las salidas están fuera de `insumos`.
- El líder puede explicar arquitectura, métricas, revisión humana y limitaciones.
