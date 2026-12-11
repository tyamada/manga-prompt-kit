param(
    [Parameter(Mandatory=$true)][string]$BuildDirectory,
    [Parameter(Mandatory=$true)][string]$Javac,
    [string]$Python = 'python',
    [string]$CubismApp = 'C:/Program Files/Live2D Cubism 5.3/app'
)
$ErrorActionPreference = 'Stop'
$sourceDirectory = $PSScriptRoot
$work = (New-Item -ItemType Directory -Force -Path $BuildDirectory).FullName
$parts = (Resolve-Path "$sourceDirectory/../../nagi-fullbody-new-art-v3-parts").Path
$renderer = (Resolve-Path "$sourceDirectory/../../nagi-fullbody-new-art-v1/source/RenderComparison.java").Path
$classPath = "$CubismApp/lib/*;$CubismApp/lib/jogl/*"
$name = 'nagi-fullbody-new-art-v3-greeting-rig-v8'
& $Python "$sourceDirectory/prepare_greeting.py" $parts $work
if ($LASTEXITCODE -ne 0) { throw 'Could not prepare the layered model input and greeting keys.' }

& $Javac --release 17 -encoding UTF-8 -cp $classPath -d $work "$sourceDirectory/NagiV3GreetingRig.java" "$sourceDirectory/GreetingPortable.java" $renderer
if ($LASTEXITCODE -ne 0) { throw 'Could not compile the Cubism project builder.' }

Push-Location -LiteralPath $work
try {
    $java = "$CubismApp/jre/bin/java.exe"
    $jvm = @('-DlogsFilePath=.','-DlogFilename=rig.log',"-Djava.library.path=$CubismApp/dll64;$CubismApp/dll64/windows-amd64",'-Djogamp.gluegen.UseTempJarCache=false','-cp',".;$classPath")
    & $java @jvm nagi.NagiV3GreetingRig 'nagi-v3-greeting-input.psd' "$name.cmo3" "$name.can3" greeting.motion3.json .
    if ($LASTEXITCODE -ne 0) { throw 'CMO3 / CAN3 generation failed.' }

    & $java @jvm nagi.GreetingPortable "$name.can3" portable.can3
    if ($LASTEXITCODE -ne 0) { throw 'CAN3 could not resolve the companion model.' }

    $preview = (New-Item -ItemType Directory -Force -Path preview).FullName
    & $Python "$sourceDirectory/render_greeting_clip.py" $CubismApp $preview
    if ($LASTEXITCODE -ne 0) { throw 'Motion preview failed.' }
}
finally {
    Pop-Location
}
