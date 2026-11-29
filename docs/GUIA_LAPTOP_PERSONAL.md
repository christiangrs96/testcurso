# Guía autosuficiente para una laptop personal

Esta guía instala y valida el proyecto desde cero en Windows 10 u 11. No requiere `C:\curso`, una máquina virtual ni el equipo corporativo. El flujo evaluado usa únicamente los 20 PDF ficticios incluidos en `insumos`.

## 1. Requisitos de la laptop

Mínimo recomendado:

- Windows 10/11 de 64 bits.
- 8 GB de RAM (16 GB si se habilitan modelos opcionales).
- 8 GB libres para Python, Tesseract, el entorno y resultados.
- Conexión a Internet solo durante la instalación de programas y paquetes.
- Permiso para instalar aplicaciones en la laptop personal.

Versiones soportadas:

- Python 3.10, 3.11, 3.12 o 3.13 de 64 bits.
- Recomendación: Python 3.12 de 64 bits, por disponibilidad amplia de ruedas binarias.
- Tesseract OCR 5.x.
- Windows PowerShell 5.1 o PowerShell 7.

Las dependencias de Python usan rangos compatibles, no números exactos de una VM. `pip` selecciona versiones que tengan rueda para el Python instalado. Al terminar, se guarda un inventario exacto del entorno con `pip freeze` si se desea reproducir esa instalación.

## 2. Instalar las herramientas externas

### 2.1 Python

1. Abra `https://www.python.org/downloads/windows/`.
2. Descargue Python 3.12 de 64 bits.
3. En la primera pantalla marque **Add python.exe to PATH**.
4. Instale para el usuario actual.
5. Cierre y abra una consola nueva.
6. Compruebe:

```powershell
py -0p
py -3.12 --version
```

Si ya tiene Python 3.10-3.13, no necesita cambiarlo. El instalador detecta automáticamente uno compatible.

### 2.2 Git

Descargue Git desde `https://git-scm.com/download/win` y acepte las opciones predeterminadas. Compruebe:

```powershell
git --version
```

### 2.3 Tesseract OCR

1. En PowerShell ejecute:

```powershell
winget search tesseract
```

2. Instale una distribución de Tesseract 5 para Windows usando el identificador exacto mostrado por `winget`, o use el instalador de UB Mannheim.
3. Durante la instalación seleccione el idioma español si está disponible.
4. Abra otra consola y compruebe:

```powershell
tesseract --version
tesseract --list-langs
```

Debe aparecer `spa` para mejor lectura en español. Si solo aparece `eng`, el proyecto puede funcionar con respaldo, pero el diagnóstico mostrará un aviso.

## 3. Obtener el repositorio

Opción Git:

```powershell
cd "$HOME\Documents"
git clone URL_DEL_REPOSITORIO Grupo-2
cd Grupo-2
```

Opción ZIP: extraiga la entrega completa en una carpeta corta, por ejemplo:

```text
C:\Users\SU_USUARIO\Documents\Grupo-2
```

Evite ejecutar dentro de una carpeta temporal. OneDrive es compatible, pero una carpeta local reduce bloqueos de sincronización. Nunca copie `.venv` desde otra PC: cada laptop crea el suyo.

Compruebe que existan:

```text
pyproject.toml
mi_pipeline\
insumos\documentos\        (20 archivos)
insumos\respuestas\        (20 JSON)
scripts\probar_e2e.ps1
```

## 4. Instalación automática recomendada

Desde la raíz, haga doble clic en `instalar_laptop.cmd` o ejecute:

```powershell
cd C:\Users\SU_USUARIO\Documents\Grupo-2
.\instalar_laptop.cmd
```

El instalador:

1. Busca automáticamente Python 3.10-3.13 (prefiere 3.12).
2. Crea `.venv` en el repositorio.
3. Actualiza `pip`, `setuptools` y `wheel`.
4. Instala el proyecto y las herramientas de prueba con rangos compatibles.
5. Localiza Tesseract en PATH y directorios comunes.
6. configura `TESSERACT_CMD` y `MI_PIPELINE_ROOT` para el usuario.
7. ejecuta `pip check`.
8. ejecuta el diagnóstico integral.

Para reconstruir un entorno dañado:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\configurar_windows.ps1 -Recrear
```

Para seleccionar un Python concreto:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\configurar_windows.ps1 -Python "py -3.11" -Recrear
```

Opcionales (no necesarios para los 20 oficios):

```powershell
# Cliente de Ollama local
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\configurar_windows.ps1 -ConLLM

# Transformers y PyTorch; descarga grande
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\configurar_windows.ps1 -ConTransformers
```

## 5. Instalación manual de respaldo

Si el instalador falla, ejecute uno por uno:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m mi_pipeline.diagnostico
```

No use `pip` sin anteponer el Python de `.venv`; así se evita instalar en otro intérprete.

## 6. Diagnóstico antes de procesar

```powershell
.\diagnosticar.cmd
```

Para un reporte que se pueda adjuntar a una incidencia:

```powershell
.\diagnosticar.cmd -Json > diagnostico.json
```

El diagnóstico verifica: versión de Python, importación y versión de paquetes, `pip check`, Tesseract, idiomas OCR, portabilidad del YAML, 20 documentos/20 respuestas, permisos de escritura y activación del entorno.

- `[OK]`: listo.
- `[AVISO]`: el flujo puede correr, pero conviene aplicar la recomendación.
- `[ERROR]`: aplique la solución que aparece debajo antes de ejecutar el lote.

## 7. Prueba completa del proyecto

Se conserva `scripts\probar_e2e.ps1` con la corrección del usuario. Ejecute:

```powershell
.\probar_e2e.cmd -Limpiar
```

Equivalente:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\probar_e2e.ps1 -Limpiar
```

El proceso tarda varios minutos porque los 20 PDF requieren OCR. Ejecuta:

1. todas las pruebas de Python;
2. el lote de 20 oficios;
3. exportación de 20 JSON;
4. exactitud contra 20 respuestas;
5. verificación de reporte, registro y CSV;
6. umbral mínimo de exactitud de 95 %.

Salida final esperada:

```text
VALIDACION OK: 20/20 documentos, 199/200 campos, exactitud 99.5%
```

El formato decimal puede aparecer como `99,5 %` según la configuración regional de Windows.

## 8. Ejecución manual

```powershell
.\.venv\Scripts\python.exe -m pytest mi_pipeline\tests -q
.\.venv\Scripts\python.exe -m mi_pipeline --entrada insumos\documentos --salida resultados --modo secuencial
.\.venv\Scripts\python.exe -m mi_pipeline.calidad.exactitud_equipo --salida resultados --solo-json
.\.venv\Scripts\python.exe -m mi_pipeline.calidad.exactitud_equipo --salida resultados --respuestas insumos\respuestas
```

Use `--modo procesos --trabajadores 2` o `4` después de validar el modo secuencial. En laptops con poca RAM use `secuencial`.

## 9. Resultados

- `resultados/json/`: un JSON por documento.
- `resultados/reporte.html`: resumen visual.
- `resultados/registro.jsonl`: eventos técnicos enmascarados.
- `resultados/exactitud_por_campo.csv`: métrica por campo.
- `resultados/revision_humana.csv`: documentos que requieren revisión.
- `resultados/resultados.duckdb`: base local, no se sube a Git.
- `resultados/parquet/`: exportaciones locales, no se suben a Git.

## 10. Congelar la instalación exacta

Después de una ejecución exitosa:

```powershell
.\.venv\Scripts\python.exe -m pip freeze > ambiente_instalado.txt
.\.venv\Scripts\python.exe -m pip check
```

`ambiente_instalado.txt` documenta las versiones resueltas en esa laptop. No reemplaza `pyproject.toml`; sirve para auditoría y reproducción en la misma versión de Python.

## 11. Limpieza

Borrar resultados y cachés, conservando `.venv`:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\limpiar_generados.ps1 -Confirm:$false
```

Borrar también `.venv` para reinstalar:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\limpiar_generados.ps1 -IncluirVenv -Confirm:$false
```

## 12. Seguridad

- Use solo los documentos ficticios incluidos.
- No copie información corporativa a la laptop personal.
- No guarde claves en YAML, `.env` o Git.
- El flujo base no envía documentos a la nube.
- Ollama es local y opcional.
- Revise `git status` antes de cada commit; `.venv`, DuckDB, Parquet y resultados temporales están ignorados.
