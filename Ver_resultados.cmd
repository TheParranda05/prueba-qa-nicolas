@echo off
if not exist "%~dp0reports\full.html" (
echo Primero ejecuta Ejecutar_pruebas.cmd.
pause
exit /b 1
)
start "" "%~dp0reports\full.html"
