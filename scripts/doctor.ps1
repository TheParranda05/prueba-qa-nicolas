$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
foreach ($probe in @(
    @{Tool='.venv/Scripts/python.exe'; Args=@('--version')},
    @{Tool='node'; Args=@('--version')},
    @{Tool='npm.cmd'; Args=@('--version')},
    @{Tool='java'; Args=@('-version')},
    @{Tool='javac'; Args=@('-version')},
    @{Tool='adb'; Args=@('devices','-l')}
)) {
    try {
        $probeArgs = $probe.Args
        & $probe.Tool @probeArgs
        if ($LASTEXITCODE -ne 0) { throw "Exit code $LASTEXITCODE" }
        Write-Host "[OK] $($probe.Tool) executes successfully"
    } catch { Write-Host "[FAIL] $($probe.Tool): $_" }
}
Write-Host "ANDROID_HOME=$env:ANDROID_HOME"
Write-Host "JAVA_HOME=$env:JAVA_HOME"
if (Test-Path 'node_modules/appium/index.js') {
    node './node_modules/appium/index.js' driver list --installed
    node './node_modules/appium/index.js' driver doctor uiautomator2
}
if (Test-Path 'apps/my-demo-app.apk') { Write-Host '[OK] APK exists' }
else { Write-Host '[FAIL] APK missing: run scripts/download-apk.ps1' }
try { Invoke-RestMethod 'http://127.0.0.1:4723/status' -TimeoutSec 3 | ConvertTo-Json -Depth 3 }
catch { Write-Host '[INFO] Appium is not listening yet; run scripts/start-lab.ps1' }
