# Variables are local to this process, not written to the Windows registry.
$ProjectRoot = Split-Path -Parent $PSScriptRoot
if (!$env:ANDROID_HOME) { $env:ANDROID_HOME = Join-Path $env:LOCALAPPDATA 'Android/Sdk' }
if (!$env:JAVA_HOME) {
    $studioJdk = Join-Path $env:ProgramFiles 'Android/Android Studio/jbr'
    if (Test-Path "$studioJdk/bin/javac.exe") { $env:JAVA_HOME = $studioJdk }
}
if ($env:JAVA_HOME) { $env:Path = "$env:JAVA_HOME/bin;$env:Path" }
$env:Path = "$env:ANDROID_HOME/platform-tools;$env:ANDROID_HOME/emulator;$env:Path"
$env:ANDROID_USER_HOME = Join-Path $ProjectRoot '.android'
$env:ANDROID_AVD_HOME = Join-Path $env:ANDROID_USER_HOME 'avd'
$env:APPIUM_HOME = $ProjectRoot
$env:npm_config_cache = Join-Path $ProjectRoot '.npm-cache'
