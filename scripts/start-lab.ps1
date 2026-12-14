param(
    [ValidatePattern('^[A-Za-z][A-Za-z0-9_-]*$')][string]$AvdName = 'QA_AVL',
    [string]$Udid = 'emulator-5556',
    [ValidateSet('software','swiftshader','host','auto','swangle')][string]$Gpu = 'software',
    [switch]$PhysicalDevice,
    [int]$BootTimeoutSeconds = 240
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
New-Item -ItemType Directory -Path reports -Force | Out-Null
$adb = Join-Path $env:ANDROID_HOME 'platform-tools/adb.exe'
if (!(Test-Path $adb)) { throw 'ADB missing. Install Android SDK Platform-Tools in Android Studio.' }
if (!(Test-Path "$env:JAVA_HOME/bin/javac.exe")) { throw 'Set JAVA_HOME to a working JDK.' }
if (!(Test-Path 'node_modules/appium/index.js')) { throw 'Run scripts/setup.ps1 first.' }
$state = ''
try { $state = & $adb -s $Udid get-state 2>$null } catch { }
$emulatorProcess = $null
if ($PhysicalDevice) {
    if ($state -ne 'device') { throw 'Physical device unavailable. Run adb devices -l and authorize USB debugging on the phone.' }
} elseif ($state -ne 'device') {
    New-Item -ItemType Directory -Path $env:ANDROID_AVD_HOME -Force | Out-Null
    $avdmanager = Join-Path $env:ANDROID_HOME 'cmdline-tools/latest/bin/avdmanager.bat'
    if (!(Test-Path "$env:ANDROID_AVD_HOME/$AvdName.ini")) {
        'no' | & $avdmanager create avd --name $AvdName --package 'system-images;android-36;google_apis_playstore;x86_64' --device pixel_6 --path "$env:ANDROID_AVD_HOME/$AvdName.avd"
        if ($LASTEXITCODE -ne 0) { throw 'Install the API 36 Google Play x86_64 system image in Android Studio.' }
    }
    if ($Udid -notmatch '^emulator-(\d+)$') { throw 'For an emulator use an ID such as emulator-5556, or pass -PhysicalDevice.' }
    $emulatorPort = $Matches[1]
    # Configure the isolated AVD before boot, instead of resizing first-boot System UI.
    $avdConfig = Join-Path $env:ANDROID_AVD_HOME "$AvdName.avd/config.ini"
    $configText = Get-Content -LiteralPath $avdConfig -Raw
    foreach ($entry in @{ 'hw.lcd.width'='720'; 'hw.lcd.height'='1600'; 'hw.lcd.density'='280'; 'hw.keyboard'='yes' }.GetEnumerator()) {
        $pattern = '(?m)^' + [regex]::Escape($entry.Key) + '=.*$'
        if ($configText -match $pattern) { $configText = [regex]::Replace($configText,$pattern,"$($entry.Key)=$($entry.Value)") }
        else { $configText += "`n$($entry.Key)=$($entry.Value)`n" }
    }
    Set-Content -LiteralPath $avdConfig -Value $configText -Encoding ASCII
    # Avoid a crash-report dialog blocking a later boot. No machine-wide settings change.
    $emulatorArgs = "-avd $AvdName -port $emulatorPort -no-snapshot -no-boot-anim -gpu $Gpu -memory 2560 -cores 2 -no-metrics -crash-report-mode disabled"
    $emulatorProcess = Start-Process -FilePath "$env:ANDROID_HOME/emulator/emulator.exe" -ArgumentList $emulatorArgs -WindowStyle Hidden -PassThru -RedirectStandardOutput "$ProjectRoot/reports/emulator.log" -RedirectStandardError "$ProjectRoot/reports/emulator-error.log"
}
if (!$PhysicalDevice) {
    $deadline = (Get-Date).AddSeconds($BootTimeoutSeconds)
    do {
        $logText = ''
        foreach ($log in @('reports/emulator.log','reports/emulator-error.log')) {
            if (Test-Path $log) { $logText += Get-Content $log -Raw }
        }
        if ($emulatorProcess -and $logText -match 'WHPX: Failed to setup partition.*80070005') {
            throw 'WHPX access denied (80070005). Close a conflicting game normally when possible, then retry, or use -PhysicalDevice -Udid YOUR_PHONE_ID. Do not disable Windows security services.'
        }
        if ($emulatorProcess -and $emulatorProcess.HasExited) { throw 'Emulator exited. Read reports/emulator*.log before retrying.' }
        $boot = ''
        try { $boot = & $adb -s $Udid shell getprop sys.boot_completed 2>$null } catch { }
        if ($boot -eq '1') { break }
        if ((Get-Date) -gt $deadline) { throw 'Emulator boot timeout. Read reports/emulator*.log. Tests have not been started.' }
        Start-Sleep -Seconds 2
    } while ($true)
    foreach ($setting in @('window_animation_scale','transition_animation_scale','animator_duration_scale')) {
        & $adb -s $Udid shell settings put global $setting 0
    }
    $focus = & $adb -s $Udid shell dumpsys window displays
    if (($focus -join "`n") -match 'Application Not Responding') {
        throw 'Android shows an Application Not Responding dialog. Recover the device UI before running tests; do not interpret this as an application test result.'
    }
}
# Export the explicitly selected ID to children; environment variables override .env in Python.
$env:ANDROID_UDID = $Udid
@{udid=$Udid; avd=$AvdName; physical=[bool]$PhysicalDevice} | ConvertTo-Json | Set-Content 'reports/selected-device.json' -Encoding ASCII
try { $null = Invoke-RestMethod 'http://127.0.0.1:4723/status' -TimeoutSec 2 }
catch {
    $script = Join-Path $PSScriptRoot 'start-appium.ps1'
    Start-Process powershell.exe -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$script`"" -WindowStyle Hidden
}
$deadline = (Get-Date).AddSeconds(60)
do {
    try {
        $status = Invoke-RestMethod 'http://127.0.0.1:4723/status' -TimeoutSec 2
        if ($status.value.ready) { break }
    } catch { }
    if ((Get-Date) -gt $deadline) { throw 'Appium startup timeout. Read reports/appium.log.' }
    Start-Sleep -Seconds 1
} while ($true)
Write-Host "Ready: $Udid and Appium 127.0.0.1:4723. Run scripts/run-tests.ps1."
