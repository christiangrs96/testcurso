[CmdletBinding()]
param(
    [string]$Python = "",
    [switch]$Recrear,
    [switch]$ConLLM,
    [switch]$ConTransformers
)

$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Write-Host ("Repositorio: {0}" -f $Repo)

function Resolver-Python {
    param([string]$Pedido)

    $candidatos = @()
    if ($Pedido) {
        $partes = @($Pedido -split " " | Where-Object { $_ })
        $candidatos += ,@($partes[0], @($partes | Select-Object -Skip 1))
    }
    else {
        $candidatos += ,@("py", @("-3.12"))
        $candidatos += ,@("py", @("-3.11"))
        $candidatos += ,@("py", @("-3.10"))
        $candidatos += ,@("py", @("-3.13"))
        $candidatos += ,@("python", @())
        $candidatos += ,@("python3", @())
    }

    foreach ($candidato in $candidatos) {
        $exe = [string]$candidato[0]
        $argsPython = @($candidato[1])
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        $ruta = & $exe @argsPython -c "import sys; ok=(3,10)<=sys.version_info[:2]<(3,14); print(sys.executable if ok else ''); raise SystemExit(0 if ok else 1)" 2>$null
        if (($LASTEXITCODE -eq 0) -and $ruta) { return ([string]$ruta).Trim() }
    }
    throw "No se encontro Python compatible. Instale Python 3.12 de 64 bits desde python.org y marque Add python.exe to PATH."
}

$PythonExe = Resolver-Python -Pedido $Python
$Version = & $PythonExe -c "import platform; print(platform.python_version())"
Write-Host ("Python seleccionado: {0} ({1})" -f $Version, $PythonExe)

$Venv = Join-Path $Repo ".venv"
if ($Recrear -and (Test-Path -LiteralPath $Venv)) {
    Write-Host "Eliminando el entorno virtual anterior..."
    Remove-Item -LiteralPath $Venv -Recurse -Force
}
if (-not (Test-Path -LiteralPath $Venv)) {
    & $PythonExe -m venv $Venv
    if ($LASTEXITCODE -ne 0) { throw "No se pudo crear .venv." }
}

$Py = Join-Path $Venv "Scripts\python.exe"
& $Py -m pip install --upgrade pip setuptools wheel
if ($LASTEXITCODE -ne 0) { throw "No se pudieron actualizar pip, setuptools y wheel." }

$extras = @("test")
if ($ConLLM) { $extras += "llm" }
if ($ConTransformers) { $extras += "transformers" }
$especificacion = "{0}[{1}]" -f $Repo, ($extras -join ",")
Write-Host ("Instalando: {0}" -f $especificacion)
& $Py -m pip install -e $especificacion
if ($LASTEXITCODE -ne 0) {
    throw "Fallo la instalacion. Ejecute scripts\diagnosticar.ps1 y revise docs\GUIA_LAPTOP_PERSONAL.md."
}

$comando = Get-Command "tesseract.exe" -ErrorAction SilentlyContinue
$tesseract = if ($comando) { $comando.Source } else { $null }
if (-not $tesseract) {
    $candidatos = @()
    if ($env:ProgramFiles) { $candidatos += (Join-Path $env:ProgramFiles "Tesseract-OCR\tesseract.exe") }
    if (${env:ProgramFiles(x86)}) { $candidatos += (Join-Path ${env:ProgramFiles(x86)} "Tesseract-OCR\tesseract.exe") }
    if ($env:LOCALAPPDATA) { $candidatos += (Join-Path $env:LOCALAPPDATA "Programs\Tesseract-OCR\tesseract.exe") }
    if ($env:USERPROFILE) { $candidatos += (Join-Path $env:USERPROFILE "scoop\apps\tesseract\current\tesseract.exe") }
    $tesseract = $candidatos | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
}
if (-not $tesseract) {
    Write-Host "Tesseract no esta instalado." -ForegroundColor Yellow
    Write-Host "Ejecute: winget search tesseract"
    Write-Host "Instale una distribucion de Tesseract 5 para Windows y vuelva a ejecutar este script."
    throw "Falta Tesseract, obligatorio para los 20 PDF escaneados."
}

$env:TESSERACT_CMD = $tesseract
$env:MI_PIPELINE_ROOT = $Repo
[Environment]::SetEnvironmentVariable("TESSERACT_CMD", $tesseract, "User")
[Environment]::SetEnvironmentVariable("MI_PIPELINE_ROOT", $Repo, "User")

Write-Host ("Tesseract: {0}" -f $tesseract)
& $tesseract --version | Select-Object -First 1
& $tesseract --list-langs

& $Py -m pip check
if ($LASTEXITCODE -ne 0) { throw "pip check encontro dependencias incompatibles." }
& $Py -m mi_pipeline.diagnostico --raiz $Repo
if ($LASTEXITCODE -ne 0) { throw "El diagnostico encontro errores. Revise las soluciones mostradas." }

Write-Host "INSTALACION OK" -ForegroundColor Green
Write-Host "Siguiente paso: powershell -ExecutionPolicy Bypass -File scripts\probar_e2e.ps1 -Limpiar"
