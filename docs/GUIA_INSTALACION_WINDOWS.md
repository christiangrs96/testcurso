# Guía de instalación en Windows

## 1. Ubicación

Confirma que el repositorio clonado esté en:

```text
C:\Users\crojass\OneDrive - SBS\Documentos\Cursos\Extracción documental\Trabajo Final\Grupo-2
```

No copies archivos desde `C:\curso`: esa ruta pertenecía al entorno del profesor y no es una dependencia del proyecto.

## 2. Requisitos

- Windows 10/11.
- Python 3.10, 3.11, 3.12 o 3.13 de 64 bits; se recomienda 3.12.
- Git.
- Tesseract OCR 5.x. Recomendado: paquete de idioma español.

Comprobaciones:

```powershell
py -0p
py -3.12 --version
git --version
tesseract --version
tesseract --list-langs
```

## 3. Configuración automatizada

Desde la raíz:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\configurar_windows.ps1
```

El script:

1. Detecta la raíz real mediante `$PSScriptRoot`.
2. Crea `.venv` dentro del repositorio.
3. Actualiza `pip`, `setuptools` y `wheel`.
4. Instala el proyecto en modo editable con dependencias de prueba.
5. Busca Tesseract en PATH y en ubicaciones estándar de Windows.
6. Define `MI_PIPELINE_ROOT` y, si corresponde, `TESSERACT_CMD` para el usuario.
7. Valida importaciones y muestra la versión.

Si Tesseract no está instalado, instálalo antes de continuar. Una opción habitual es UB Mannheim y agregar `spa.traineddata` al directorio `tessdata`.

## 4. Activación manual

```powershell
.\.venv\Scripts\Activate.ps1
python -m mi_pipeline --version
python -m pytest mi_pipeline/tests -q
```

## 5. Rutas y OneDrive

- El código no concatena rutas absolutas.
- Los argumentos `--entrada` y `--salida` aceptan rutas relativas o absolutas.
- Usa comillas simples o dobles en PowerShell porque la ruta contiene espacios y una tilde.
- Si OneDrive bloquea temporalmente un archivo, el pipeline reintenta con espera creciente.
- No ejecutes con `resultados` dentro de `insumos/documentos`; el control de arranque lo impide.

## 6. Solución de problemas

- **No se encontró Tesseract:** define `$env:TESSERACT_CMD` con la ruta completa a `tesseract.exe`.
- **Idioma spa no disponible:** instala `spa.traineddata`; mientras tanto el pipeline usa un idioma disponible y conserva la revisión humana.
- **PowerShell bloquea scripts:** `Set-ExecutionPolicy -Scope Process Bypass` solo afecta la sesión actual.
- **Error al instalar:** elimina `.venv`, vuelve a ejecutar el script y revisa que Python sea 3.11/3.12.
- **Archivo bloqueado por OneDrive:** cierra el PDF/CSV en otras aplicaciones y repite.
