@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "scripts\configurar_windows.ps1" %*
exit /b %ERRORLEVEL%
