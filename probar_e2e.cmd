@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "scripts\probar_e2e.ps1" %*
exit /b %ERRORLEVEL%
