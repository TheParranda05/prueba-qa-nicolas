param([switch]$SinKafka)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
& "$PSScriptRoot/start-lab.ps1"
$selected = Get-Content -LiteralPath 'reports/selected-device.json' -Raw | ConvertFrom-Json
$adb = Join-Path $env:ANDROID_HOME 'platform-tools/adb.exe'
$null = & $adb -s $selected.udid shell uiautomator dump /sdcard/qa-video-window.xml
if ($LASTEXITCODE -ne 0) { throw 'Android todavia no esta listo. Revisa la ventana del emulador y vuelve a preparar.' }
$screen = (& $adb -s $selected.udid shell cat /sdcard/qa-video-window.xml) -join "`n"
if ($LASTEXITCODE -ne 0 -or $screen -notmatch '<hierarchy') { throw 'No se pudo comprobar la pantalla de Android. Revisa el emulador antes de grabar.' }
if ($screen -match '(?i)isn.t responding|not responding|no responde|Application Not Responding') {
    throw 'Android muestra un aviso de que no responde. Recupera la pantalla antes de iniciar las pruebas.'
}
& ./.venv/Scripts/python.exe -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Revisar las dependencias de Python antes de grabar.' }
if (!$SinKafka) { & "$PSScriptRoot/start-kafka.ps1" }
Write-Host ''
Write-Host 'Preparacion terminada. Haz un ensayo con Ejecutar_pruebas.cmd.'
Write-Host 'Para el video: muestra tu rostro, el emulador, la consola y los resultados.'
