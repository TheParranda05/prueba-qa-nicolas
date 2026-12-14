$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
New-Item -ItemType Directory -Path reports -Force | Out-Null
& node './node_modules/appium/index.js' --address 127.0.0.1 --port 4723 --log './reports/appium.log' --log-timestamp
