param(
    [Parameter(Mandatory=$true)][string]$BuildDirectory,
    [Parameter(Mandatory=$true)][string]$Javac,
    [string]$Python='python',
    [string]$CubismApp='C:/Program Files/Live2D Cubism 5.3/app'
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$work=(New-Item -ItemType Directory -Force $BuildDirectory).FullName
$shared="$root/nagi-fullbody-new-art-v3-bow-rig-v1/source"
$name='nagi-fullbody-new-art-v3-shift-rig-v3'
$classpath="$CubismApp/lib/*;$CubismApp/lib/jogl/*"
& $Python "$root/nagi-fullbody-new-art-v3-shift-rig-v1/source/prepare_shift.py" "$root/nagi-fullbody-new-art-v3/art" "$root/nagi-fullbody-new-art-v3-parts" $work
if ($LASTEXITCODE) { throw 'Could not prepare the weight-shift artwork.' }
& $Python "$root/nagi-fullbody-new-art-v3-shift-rig-v2/source/repair_shift_hem.py" $work "$root/nagi-fullbody-new-art-v3/art"
if ($LASTEXITCODE) { throw 'Could not repair the hem from the source drawings.' }
& $Python "$PSScriptRoot/refine_shift_hands.py" $work "$root/nagi-fullbody-new-art-v3/art" "$root/nagi-fullbody-new-art-v3-parts"
if ($LASTEXITCODE) { throw 'Could not refine the cuff and fingertip contours.' }
# Use the same stepped-frame animation exporter and SDK format as the bow.
$exporter=[IO.File]::ReadAllText("$shared/BowModel.java")
$exporter=$exporter.Replace('BowModel','ShiftModel').Replace('nagi-fullbody-new-art-v3-bow-rig-v1',$name)
$exporter=$exporter.Replace('LAST = 80','LAST = 102').Replace('ParamNagiBowFrame','ParamNagiShiftFrame')
$exporter=$exporter.Replace('お礼','左右の重心移動').Replace('bow.motion3.json','shift.motion3.json').Replace('「左右の重心移動」v1','「左右の重心移動」v3')
[IO.File]::WriteAllText("$work/ShiftModel.java",$exporter)
$verify=[IO.File]::ReadAllText("$shared/VerifyBow.java")
$verify=$verify.Replace('VerifyBow','VerifyShift').Replace('ParamNagiBowFrame','ParamNagiShiftFrame').Replace('Bow%02d','Shift%03d')
[IO.File]::WriteAllText("$work/VerifyShift.java",$verify)
& $Javac --release 17 -encoding UTF-8 -cp $classpath -d $work "$work/ShiftModel.java" "$work/VerifyShift.java" `
    "$root/nagi-fullbody-new-art-v1/source/BuildNagi.java" "$root/nagi-fullbody-new-art-v1/source/RenderComparison.java" `
    "$root/nagi-fullbody-new-art-v3-greeting-rig-v8/source/NagiV3GreetingRig.java"
if ($LASTEXITCODE) { throw 'Could not compile the weight-shift exporter.' }
Push-Location -LiteralPath $work
try {
    & "$CubismApp/jre/bin/java.exe" '-Xmx3g' '-DlogsFilePath=.' '-DlogFilename=shift.log' `
      "-Djava.library.path=$CubismApp/dll64;$CubismApp/dll64/windows-amd64" `
      '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$classpath" nagi.ShiftModel
    if ($LASTEXITCODE) { throw 'Could not save the model and animation.' }
}
finally {
    Pop-Location
}
