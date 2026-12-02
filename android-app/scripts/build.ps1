param([switch]$TestsOnly)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$appRoot = Join-Path $projectRoot 'android-app'
$toolRoot = Join-Path $projectRoot 'tools/android'
if (Test-Path "$toolRoot/jdk/bin/jlink.exe") { $env:JAVA_HOME = Join-Path $toolRoot 'jdk' }
elseif (-not $env:JAVA_HOME -or -not (Test-Path "$env:JAVA_HOME/bin/jlink.exe")) {
    throw 'Run bootstrap_tools.py or set JAVA_HOME to a full JDK 17+ that includes jlink.'
}
$env:ANDROID_HOME = Join-Path $toolRoot 'sdk'
$env:ANDROID_SDK_ROOT = $env:ANDROID_HOME
$env:ANDROID_USER_HOME = Join-Path $toolRoot 'user'
$env:GRADLE_USER_HOME = Join-Path $toolRoot 'gradle-cache'
$env:DEBUG = ''
$gradleCli = Join-Path $toolRoot 'gradle-8.7/bin/gradle.bat'
if (-not (Test-Path $gradleCli)) { throw 'Run bootstrap_tools.py and install the SDK first; see docs/Build-Manual.md.' }
$keyFolder = Join-Path $appRoot '.signing'
New-Item -ItemType Directory -Force $keyFolder | Out-Null
$keyFile = Join-Path $keyFolder 'debug.keystore'
if (-not (Test-Path $keyFile)) {
    $ErrorActionPreference = 'Continue' # keytool writes successful status to stderr on Windows.
    & "$env:JAVA_HOME/bin/keytool.exe" -genkeypair -keystore $keyFile -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname 'CN=Android Debug,O=Triterria,C=IN'
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    $ErrorActionPreference = 'Stop'
}
$tasks = @('testDebugUnitTest')
if (-not $TestsOnly) { $tasks += @('assembleDebug', 'lintDebug') }
$ErrorActionPreference = 'Continue' # Gradle warnings on stderr are not build failures.
& $gradleCli -p $appRoot --no-daemon --console=plain @tasks
exit $LASTEXITCODE
