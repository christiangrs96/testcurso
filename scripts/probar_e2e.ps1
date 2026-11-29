[CmdletBinding()]
param(
    [switch]$Limpiar,
    [ValidateSet("secuencial", "procesos")][string]$Modo = "secuencial",
    [int]$Trabajadores = 4,
    [double]$ExactitudMinima = 0.95
)
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Py = Join-Path $Repo ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) { throw "No existe .venv. Ejecute primero scripts\configurar_windows.ps1" }
Set-Location $Repo

$docs = @(Get-ChildItem "insumos\documentos" -File)
$respuestas = @(Get-ChildItem "insumos\respuestas" -Filter *.json -File)
if ($docs.Count -ne 20 -or $respuestas.Count -ne 20) { throw "Se esperaban 20 documentos y 20 respuestas; hay $($docs.Count) y $($respuestas.Count)." }
if ($Limpiar -and (Test-Path "resultados")) { Remove-Item "resultados" -Recurse -Force }

& $Py -m pytest mi_pipeline/tests -q
if ($LASTEXITCODE -ne 0) { throw "Falló pytest." }

$argumentos = @("-m", "mi_pipeline", "--entrada", "insumos/documentos", "--salida", "resultados", "--modo", $Modo)
if ($Modo -eq "procesos") { $argumentos += @("--trabajadores", $Trabajadores) }
& $Py @argumentos
if ($LASTEXITCODE -ne 0) { throw "Falló el pipeline." }

& $Py -m mi_pipeline.calidad.exactitud_equipo --salida resultados --solo-json
if ($LASTEXITCODE -ne 0) { throw "Falló la exportación JSON." }
& $Py -m mi_pipeline.calidad.exactitud_equipo --salida resultados --respuestas insumos/respuestas
if ($LASTEXITCODE -ne 0) { throw "Falló la medición de exactitud." }

$json = @(Get-ChildItem "resultados\json" -Filter *.json -File)
if ($json.Count -ne 20) { throw "Se esperaban 20 JSON y se generaron $($json.Count)." }
foreach ($ruta in @("resultados\reporte.html", "resultados\registro.jsonl", "resultados\exactitud_por_campo.csv", "resultados\revision_humana.csv")) {
    if (-not (Test-Path $ruta)) { throw "Falta $ruta" }
}
$filas = Import-Csv "resultados\exactitud_por_campo.csv"
$esperados = ($filas | Measure-Object esperados -Sum).Sum
$correctos = ($filas | Measure-Object correctos -Sum).Sum
$exactitud = [double]$correctos / [double]$esperados
if ($exactitud -lt $ExactitudMinima) { throw "Exactitud $exactitud menor que el mínimo $ExactitudMinima." }
Write-Host ("VALIDACION OK: {0}/20 documentos, {1}/{2} campos, exactitud {3:P1}" -f $json.Count, $correctos, $esperados, $exactitud) -ForegroundColor Green
