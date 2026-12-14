param([string]$Jdk17 = $env:JAVA_HOME)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
if (!$Jdk17) { throw 'Indica -Jdk17 con la carpeta de JDK 17.' }
$env:JAVA_HOME=$Jdk17
if (!$env:ANDROID_HOME) { $env:ANDROID_HOME=Join-Path $env:LOCALAPPDATA 'Android/Sdk' }
Push-Location (Join-Path $ProjectRoot 'app-android')
try {
    $sdk=$env:ANDROID_HOME.Replace('\','/')
    Set-Content -LiteralPath local.properties -Value "sdk.dir=$sdk" -Encoding ascii
    & ./gradlew.bat :app:assembleDebug -PsauceMobileBetaDisabled=true --no-daemon --console=plain
    if ($LASTEXITCODE -ne 0) { throw 'Fallo al compilar la app.' }
    Copy-Item -LiteralPath app/build/outputs/apk/debug/app-debug.apk -Destination (Join-Path $ProjectRoot 'apps/my-demo-app.apk') -Force
    (Get-FileHash -LiteralPath (Join-Path $ProjectRoot 'apps/my-demo-app.apk') -Algorithm SHA256).Hash | Set-Content -LiteralPath (Join-Path $ProjectRoot 'apps/apk.sha256') -Encoding ascii
    Write-Host 'APK reconstruida. La firma local y el SHA256 pueden cambiar: registra el nuevo hash antes de distribuirla.'
} finally { Pop-Location }

