$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
$studioExe = Join-Path $env:ProgramFiles 'Android/Android Studio/bin/studio64.exe'
if (!(Test-Path $studioExe)) { throw 'Android Studio not found at the usual installation path' }
# Explicitly requested interactive IDE window.
Start-Process -FilePath $studioExe -ArgumentList "`"$ProjectRoot`"" -WindowStyle Normal
