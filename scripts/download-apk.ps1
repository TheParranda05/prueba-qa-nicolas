$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
$apk = Join-Path $ProjectRoot 'apps/my-demo-app.apk'
if (!(Test-Path $apk)) { throw 'Falta la APK corregida. Copia apps/my-demo-app.apk de la entrega o ejecuta scripts/build-app.ps1 con JDK 17 y SDK Android.' }
$expected = (Get-Content (Join-Path $ProjectRoot 'apps/apk.sha256') -Raw).Trim()
if ((Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash -ne $expected) { throw 'La APK no corresponde a la version verificada de esta entrega.' }
Write-Host 'APK modificada 2.3.0-qa.1, SHA256 verificado.'

