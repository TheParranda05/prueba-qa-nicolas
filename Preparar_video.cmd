@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\preparar-video.ps1"
if errorlevel 1 echo Revisa el mensaje anterior antes de grabar.
pause
