[CmdletBinding(SupportsShouldProcess=$true)]
param([switch]$IncluirVenv)
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$objetivos = @(
    (Join-Path $Repo "resultados"),
    (Join-Path $Repo ".pytest_cache"),
    (Join-Path $Repo "build"),
    (Join-Path $Repo "dist")
)
if ($IncluirVenv) { $objetivos += (Join-Path $Repo ".venv") }
foreach ($objetivo in $objetivos) {
    if ((Test-Path -LiteralPath $objetivo) -and $PSCmdlet.ShouldProcess($objetivo, "Eliminar")) {
        Remove-Item -LiteralPath $objetivo -Recurse -Force
    }
}
Get-ChildItem -LiteralPath $Repo -Directory -Recurse -Force -Filter "__pycache__" -ErrorAction SilentlyContinue |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem -LiteralPath $Repo -File -Recurse -Force -Filter "*.pyc" -ErrorAction SilentlyContinue |
    Remove-Item -Force -ErrorAction SilentlyContinue
Write-Host "Limpieza terminada." -ForegroundColor Green
