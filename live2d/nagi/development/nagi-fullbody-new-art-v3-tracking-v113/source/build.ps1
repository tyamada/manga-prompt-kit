param(
 [Parameter(Mandatory=$true)][string]$BuildDirectory,
 [Parameter(Mandatory=$true)][string]$Javac,
 [string]$CubismApp='C:/Program Files/Live2D Cubism 5.3/app'
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$work=(Resolve-Path $BuildDirectory).Path
$cp="$CubismApp/lib/*;$CubismApp/lib/jogl/*"
& $Javac --release 17 -encoding UTF-8 -cp $cp -d $work "$work/TrackingModel.java" `
  "$root/nagi-fullbody-new-art-v1/source/BuildNagi.java" "$root/nagi-fullbody-new-art-v3-greeting-rig-v8/source/NagiV3GreetingRig.java" `
  "$root/nagi-fullbody-new-art-v1/source/RenderComparison.java" "$root/nagi-fullbody-new-art-v3-tracking-v14/source/VerifyTurn.java"
if ($LASTEXITCODE) { throw 'Could not compile the tracking model.' }
Push-Location -LiteralPath $work
try {
 & "$CubismApp/jre/bin/java.exe" '-Xmx8g' '-DlogsFilePath=.' '-DlogFilename=track.log' `
   "-Djava.library.path=$CubismApp/dll64;$CubismApp/dll64/windows-amd64" `
   '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$cp" nagi.TrackingModel
 if ($LASTEXITCODE) { throw 'Could not export the tracking model.' }
} finally {
 Pop-Location
}
