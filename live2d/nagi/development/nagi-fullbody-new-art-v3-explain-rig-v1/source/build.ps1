param(
    [Parameter(Mandatory=$true)][string]$BuildDirectory,
    [Parameter(Mandatory=$true)][string]$Javac,
    [string]$Python='python',
    [string]$CubismApp='C:/Program Files/Live2D Cubism 5.3/app'
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$work=(New-Item -ItemType Directory -Force $BuildDirectory).FullName
$classpath="$CubismApp/lib/*;$CubismApp/lib/jogl/*"
& $Python "$PSScriptRoot/prepare_explain.py" "$root/nagi-fullbody-new-art-v3/art" "$root/nagi-fullbody-new-art-v3-parts" $work
if ($LASTEXITCODE -ne 0) { throw 'Could not prepare explain frames.' }
& $Javac --release 17 -encoding UTF-8 -cp $classpath -d $work "$PSScriptRoot/ExplainModel.java" "$PSScriptRoot/VerifyExplain.java" `
    "$root/nagi-fullbody-new-art-v1/source/BuildNagi.java" "$root/nagi-fullbody-new-art-v1/source/RenderComparison.java" `
    "$root/nagi-fullbody-new-art-v3-greeting-rig-v8/source/NagiV3GreetingRig.java"
if ($LASTEXITCODE -ne 0) { throw 'Could not compile ExplainModel.' }
Push-Location -LiteralPath $work
try {
    & "$CubismApp/jre/bin/java.exe" '-Xmx2g' '-DlogsFilePath=.' '-DlogFilename=explain.log' `
        "-Djava.library.path=$CubismApp/dll64;$CubismApp/dll64/windows-amd64" `
        '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$classpath" nagi.ExplainModel
    if ($LASTEXITCODE -ne 0) { throw 'Could not export explain CMO3/CAN3.' }
}
finally {
    Pop-Location
}
