@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\run-tests.ps1" -Suite full
if errorlevel 1 echo Hubo un fallo. Revisa el reporte antes de grabar otra toma.
pause
