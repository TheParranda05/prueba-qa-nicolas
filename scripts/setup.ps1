param([string]$Python = '')
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
if (!(Test-Path '.venv/Scripts/python.exe')) {
    $candidates = @('py','python')
    if ($Python) { $candidates = @($Python) }
    $workingPython = $null
    foreach ($candidate in $candidates) {
        try {
            & $candidate -c 'import sys; assert sys.version_info >= (3,12); print(sys.executable)'
            if ($LASTEXITCODE -eq 0) { $workingPython = $candidate; break }
        } catch { Write-Host "Unusable Python candidate: $candidate" }
    }
    if (!$workingPython) { throw 'Install Python 3.12+ or pass -Python with the full path to a working python.exe' }
    & $workingPython -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'venv creation failed' }
}
& ./.venv/Scripts/python.exe -m pip install -r requirements-lock.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed' }
& npm.cmd ci --no-audit --no-fund
if ($LASTEXITCODE -ne 0) { throw 'Appium dependency installation failed' }
if (!(Test-Path '.env')) { Copy-Item '.env.example' '.env' }
& "$PSScriptRoot/download-apk.ps1"
& ./.venv/Scripts/python.exe -m pytest checks -q
if ($LASTEXITCODE -ne 0) { throw 'Offline checks failed' }
Write-Host 'Dependencies ready. Run scripts/start-lab.ps1, then scripts/run-tests.ps1.'
