# Diagnóstico y solución de problemas

Empiece siempre con:

```powershell
.\diagnosticar.cmd
```

## Python no encontrado

**Síntoma:** `No se encontro Python compatible`, `py no se reconoce` o `python no se reconoce`.

**Solución:** instale Python 3.12 de 64 bits desde python.org, marque **Add python.exe to PATH**, cierre PowerShell y vuelva a abrirlo. Compruebe `py -0p`.

## Se creó `.venv` con otro Python

**Síntoma:** paquetes sin rueda, `requires a different Python` o el diagnóstico muestra un Python no compatible.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\configurar_windows.ps1 -Python "py -3.12" -Recrear
```

## `pip` instala en un lugar distinto

Use siempre:

```powershell
.\.venv\Scripts\python.exe -m pip ...
```

No use un `pip.exe` global.

## No hay versión compatible de una dependencia

1. Actualice herramientas:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
```

2. Reintente:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
```

3. Si persiste, use Python 3.12 y recree `.venv`. No edite el código para fijar una versión aleatoria.

## Tesseract no encontrado

**Síntoma:** `No se encontró Tesseract`, `tesseract is not installed` o diagnóstico `[ERROR] Tesseract`.

```powershell
winget search tesseract
```

Instale Tesseract 5, abra otra consola y ejecute `tesseract --version`. Si está instalado fuera de PATH:

```powershell
$env:TESSERACT_CMD = 'C:\Program Files\Tesseract-OCR\tesseract.exe'
[Environment]::SetEnvironmentVariable('TESSERACT_CMD', $env:TESSERACT_CMD, 'User')
```

## Falta el idioma español

**Síntoma:** diagnóstico `[AVISO] Idioma OCR`.

Copie `spa.traineddata` al directorio `tessdata` de Tesseract o modifique la instalación para agregar español. Compruebe `tesseract --list-langs`. El pipeline tiene respaldo, por lo que esto es aviso, no bloqueo.

## ParserError de PowerShell

Se conserva la corrección del usuario en `scripts\probar_e2e.ps1`. Ejecute preferentemente:

```powershell
.\probar_e2e.cmd -Limpiar
```

El `.cmd` usa `-ExecutionPolicy Bypass`. Si el archivo fue alterado por un editor, restaure la versión del repositorio y evite cambiar su codificación.

## Ejecución de scripts deshabilitada

Use el lanzador `.cmd` o:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\probar_e2e.ps1 -Limpiar
```

No es necesario cambiar la política permanente del sistema.

## OneDrive bloquea archivos

**Síntoma:** `PermissionError`, base bloqueada o no se puede borrar `resultados`.

- Cierre Excel, navegador, visor de PDF y DuckDB.
- Pause temporalmente la sincronización.
- Use una carpeta local como `C:\Users\usuario\Documents\Grupo-2`.
- Repita con `-Limpiar`.

## `pytest` muestra pruebas omitidas

Son esperables cuatro omisiones cuando no se instaló Ollama/modelos y no está el corpus complementario del profesor. El criterio del flujo B es que todas las pruebas aplicables pasen y no haya fallos.

## Exactitud inferior a 95 %

1. Confirme que hay exactamente 20 PDF originales y 20 respuestas.
2. Compruebe que Tesseract funciona.
3. Instale `spa.traineddata`.
4. Borre `resultados` y repita.
5. No edite ni convierta los PDF; Git los trata como binarios.
6. Abra `resultados/revision_humana.csv` y `exactitud_por_campo.csv`.

## La segunda corrida salta documentos

Es idempotencia: la base recuerda huellas ya procesadas. Use `-Limpiar` o elimine `resultados` para una medición nueva.

## DuckDB o Parquet fallan

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pip install --upgrade "duckdb>=1,<2" "pandas>=2,<3.1"
```

Luego recree resultados. El respaldo SQLite interno es solo para diagnóstico restringido; una laptop normal debe usar DuckDB real.

## Ollama no responde

Ollama es opcional para el flujo B. Solo si se desea probar LLM:

1. instale Ollama;
2. ejecute el instalador con `-ConLLM`;
3. descargue el modelo indicado por `mi_pipeline/config/pipeline.yaml`;
4. confirme `ollama list`.

## Solicitar soporte con evidencia

Adjunte sin documentos:

```powershell
.\diagnosticar.cmd -Json > diagnostico.json
.\.venv\Scripts\python.exe -m pip freeze > ambiente_instalado.txt
git status > estado_git.txt
```

No adjunte `.env`, documentos personales, bases ni modelos.
