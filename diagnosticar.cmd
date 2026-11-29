@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "scripts\diagnosticar.ps1" %*
exit /b %ERRORLEVEL%
