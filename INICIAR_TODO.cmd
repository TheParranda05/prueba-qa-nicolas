@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\start-lab.ps1
if errorlevel 1 goto finish
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\start-kafka.ps1
if errorlevel 1 goto finish
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts\run-tests.ps1 -Suite full
:finish
pause
