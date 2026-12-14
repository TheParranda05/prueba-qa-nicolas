param([ValidateSet('all','full','services','mobile','api','event','checks','correcciones')][string]$Suite = 'all')
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
$targets = switch ($Suite) {
    'all' { @('mobile-tests/specs','api-tests/specs') }
    'full' { @('mobile-tests/specs','api-tests/specs','event-tests/specs') }
    'services' { @('api-tests/specs','event-tests/specs') }
    'mobile' { @('mobile-tests/specs') }
    'api' { @('api-tests/specs') }
    'event' { @('event-tests/specs') }
    'correcciones' { @('mobile-tests/regresion') }
    'checks' { @('checks') }
}
New-Item -ItemType Directory -Path reports -Force | Out-Null
if ($Suite -in @('all','full','mobile','correcciones') -and !$env:ANDROID_UDID -and (Test-Path 'reports/selected-device.json')) {
    $selectedDevice = Get-Content 'reports/selected-device.json' -Raw | ConvertFrom-Json
    $env:ANDROID_UDID = $selectedDevice.udid
}
& ./.venv/Scripts/python.exe -m pytest @targets -v -s "--html=reports/$Suite.html" --self-contained-html "--junitxml=reports/$Suite.xml"
$testExitCode = $LASTEXITCODE
& ./.venv/Scripts/python.exe scripts/generate-study.py
exit $testExitCode
