[CmdletBinding()]
param([switch]$Json)
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Py = Join-Path $Repo ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $Py -PathType Leaf)) {
    throw "No existe .venv. Ejecute scripts\configurar_windows.ps1."
}
$argumentos = @("-m", "mi_pipeline.diagnostico", "--raiz", $Repo)
if ($Json) { $argumentos += "--json" }
& $Py @argumentos
exit $LASTEXITCODE
