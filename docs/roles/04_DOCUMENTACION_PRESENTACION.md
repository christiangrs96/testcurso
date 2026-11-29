# Rol 4 — Documentación y presentación

## Objetivo

Convertir el trabajo técnico en una entrega instalable, auditable y explicable, con reporte, monitoreo, acta y guía suficiente para que otra persona ejecute sin asistencia.

## Responsabilidades

- Mantener `almacenamiento/`, `monitoreo/`, `docs/` y `documentacion/`.
- Verificar que DuckDB, Parquet, HTML y JSON sean coherentes.
- Revisar enmascaramiento del registro.
- Mantener README, guía de laptop, solución de problemas y guías por rol.
- Completar el acta con personas, PR, aportes, rescates y cifras reales.
- Preparar exposición: problema, arquitectura, demo, métricas, revisión y limitaciones.

## Archivos propios

```text
mi_pipeline/almacenamiento/
mi_pipeline/monitoreo/
docs/
documentacion/ACTA_EQUIPO.docx
documentacion/NOTAS_ACTA.md
README.md
```

## Entradas

- Resultados E2E validados.
- Historial Git/PR de cada rol.
- Métricas de calidad y registro JSONL.

## Salidas

- `reporte.html`.
- `registro.jsonl` sin fugas.
- Documentación de instalación/operación.
- Acta completa.
- Guion de presentación y evidencias.

## Comandos

```powershell
Start-Process resultados\reporte.html
Get-Content resultados\registro.jsonl -TotalCount 3
Select-String -Path resultados\registro.jsonl -Pattern '\b99\d{6}\b','@ejemplo\.pe','999 000 \d{3}'
.\diagnosticar.cmd -Json > diagnostico.json
git log --oneline --decorate -20
```

La búsqueda de datos ficticios sensibles debe devolver cero coincidencias sin enmascarar.

## Contenido mínimo de la presentación

1. Objetivo y documentos ficticios.
2. Arquitectura por etapas.
3. Portabilidad en laptop personal.
4. Demo E2E.
5. 20 documentos, estados y rendimiento.
6. Exactitud por campo y revisión humana.
7. Seguridad, limitaciones y mejoras.
8. Aportes por integrante y PR.

## Criterios de aceptación

- Una persona nueva instala siguiendo una sola guía.
- Todos los comandos están copiados y probados.
- Reporte y registro corresponden a la misma corrida.
- El acta no inventa nombres ni PR.
- No se publican `.venv`, bases, modelos, secretos ni documentos ajenos al curso.
- README enlaza las cuatro guías de rol y la solución de problemas.
