$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
if (!(Test-Path 'reports/kafka.pid')) { Write-Host 'No Kafka PID recorded for this project.'; return }
$kafkaProcessId = [int](Get-Content 'reports/kafka.pid' -Raw)
$kafkaProcess = Get-CimInstance Win32_Process -Filter "ProcessId=$kafkaProcessId"
if (!$kafkaProcess) { Write-Host 'The recorded Kafka process is no longer running.'; return }
if ($kafkaProcess.CommandLine -notlike "*$ProjectRoot*" -or $kafkaProcess.CommandLine -notmatch 'kafka.Kafka') {
    throw 'PID does not match this project Kafka broker; no process was stopped.'
}
Stop-Process -Id $kafkaProcessId
Write-Host 'Stopped this project Kafka broker. Stored events remain in reports/kafka-data.'
