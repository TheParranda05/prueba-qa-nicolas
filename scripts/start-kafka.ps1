param([switch]$Foreground)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/environment.ps1"
Set-Location $ProjectRoot
$version = '4.1.2'
$tools = Join-Path $ProjectRoot '.tools/kafka'
$kafkaPath = Join-Path $tools "kafka_2.13-$version"
$java = Join-Path $env:JAVA_HOME 'bin/java.exe'
if (!(Test-Path $java)) { throw 'Set JAVA_HOME to a JDK 17 or later before starting Kafka' }
if (!$Foreground) {
$probe = New-Object System.Net.Sockets.TcpClient
try { $probe.Connect('127.0.0.1',19092); Write-Host 'A service already listens on 19092. Run the event suite to verify Kafka.'; return }
catch { }
finally { $probe.Dispose() }
}
New-Item -ItemType Directory -Path $tools,'reports/kafka-data' -Force | Out-Null
if (!(Test-Path "$kafkaPath/libs")) {
    $archive = Join-Path $tools 'kafka.tgz'
    $checksumFile = Join-Path $tools 'kafka.sha512'
    $url = "https://archive.apache.org/dist/kafka/$version/kafka_2.13-$version.tgz"
    Invoke-WebRequest $url -OutFile $archive -TimeoutSec 180
    Invoke-WebRequest "$url.sha512" -OutFile $checksumFile -TimeoutSec 30
    $expected = ((Get-Content $checksumFile) -join '') -replace '^.*?:','' -replace '\s',''
    if ((Get-FileHash $archive -Algorithm SHA512).Hash -ne $expected) { throw 'Kafka SHA512 mismatch' }
    & tar.exe -xzf $archive -C $tools
    if ($LASTEXITCODE -ne 0) { throw 'Kafka extraction failed' }
}
# Raw Java + wildcard classpath avoids Windows .bat path-length problems.
$classpath = Join-Path $kafkaPath 'libs/*'
$configPath = Join-Path $ProjectRoot 'reports/kafka-local.properties'
$dataPath = (Join-Path $ProjectRoot 'reports/kafka-data').Replace('\','/')
@"
process.roles=broker,controller
node.id=1
controller.quorum.bootstrap.servers=127.0.0.1:19093
listeners=PLAINTEXT://127.0.0.1:19092,CONTROLLER://127.0.0.1:19093
advertised.listeners=PLAINTEXT://127.0.0.1:19092,CONTROLLER://127.0.0.1:19093
controller.listener.names=CONTROLLER
listener.security.protocol.map=CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT
inter.broker.listener.name=PLAINTEXT
log.dirs=$dataPath
num.partitions=1
offsets.topic.replication.factor=1
transaction.state.log.replication.factor=1
transaction.state.log.min.isr=1
group.initial.rebalance.delay.ms=0
"@ | Set-Content -LiteralPath $configPath -Encoding ASCII
$log4j = (Join-Path $kafkaPath 'config/log4j2.yaml').Replace('\','/')
$logging = "-Dlog4j.configurationFile=$log4j"
if (!(Test-Path 'reports/kafka-data/meta.properties')) {
    $uuidOutput = & $java $logging -cp $classpath kafka.tools.StorageTool random-uuid
    if ($LASTEXITCODE -ne 0) { throw 'Kafka cluster UUID generation failed' }
    $clusterId = @($uuidOutput | Where-Object { $_ -match '^[A-Za-z0-9_-]{22}$' }) | Select-Object -Last 1
    if (!$clusterId) { throw 'Kafka did not return a valid cluster UUID' }
    & $java $logging -cp $classpath kafka.tools.StorageTool format --standalone -t $clusterId -c $configPath
    if ($LASTEXITCODE -ne 0) { throw 'Kafka storage initialization failed' }
}
if ($Foreground) {
    & $java -Xms256m -Xmx512m $logging -cp $classpath kafka.Kafka $configPath
    exit $LASTEXITCODE
}
$server = Start-Process -FilePath $java -ArgumentList "-Xms256m -Xmx512m `"$logging`" -cp `"$classpath`" kafka.Kafka `"$configPath`"" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$ProjectRoot/reports/kafka.log" -RedirectStandardError "$ProjectRoot/reports/kafka-error.log"
$server.Id | Set-Content 'reports/kafka.pid'
$deadline = (Get-Date).AddSeconds(90)
do {
    if ($server.HasExited) { throw 'Kafka exited. Read reports/kafka-error.log' }
    $client = New-Object System.Net.Sockets.TcpClient
    try { $client.Connect('127.0.0.1',19092); Write-Host 'Kafka ready on 127.0.0.1:19092'; return }
    catch { }
    finally { $client.Dispose() }
    if ((Get-Date) -gt $deadline) { throw 'Kafka startup timeout. Read reports/kafka.log' }
    Start-Sleep -Seconds 1
} while ($true)

