param(
    [Parameter(Mandatory=$true)][string]$BuildDirectory,
    [Parameter(Mandatory=$true)][string]$Javac,
    [string]$Python='python',
    [string]$CubismApp='C:/Program Files/Live2D Cubism 5.3/app'
)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../..").Path
$work=(New-Item -ItemType Directory -Force $BuildDirectory).FullName
$prior="$root/nagi-fullbody-new-art-v3-bow-rig-v1"
$name='nagi-fullbody-new-art-v3-bow-rig-v6'
$classpath="$CubismApp/lib/*;$CubismApp/lib/jogl/*"
& $Python "$prior/source/prepare_bow.py" "$root/nagi-fullbody-new-art-v3/art" "$root/nagi-fullbody-new-art-v3-parts" $work
if ($LASTEXITCODE) { throw 'Could not prepare original geometry.' }
& $Python "$root/nagi-fullbody-new-art-v3-bow-rig-v2/source/soften_sleeves.py" $work "$root/nagi-fullbody-new-art-v3-parts"
if ($LASTEXITCODE) { throw 'Could not reproduce v2 sleeve shading.' }
& $Python "$root/nagi-fullbody-new-art-v3-bow-rig-v3/source/restore_sleeve_shading.py" $work "$root/nagi-fullbody-new-art-v3-parts" "$root/nagi-fullbody-new-art-v3/art"
if ($LASTEXITCODE) { throw 'Could not restore the original sleeve shading.' }
& $Python "$root/nagi-fullbody-new-art-v3-bow-rig-v4/source/refine_bow_entry.py" $work "$root/nagi-fullbody-new-art-v3-parts" "$root/nagi-fullbody-new-art-v3/art"
if ($LASTEXITCODE) { throw 'Could not align the collar, hair and entry widths.' }
& $Python "$root/nagi-fullbody-new-art-v3-bow-rig-v5/source/refine_bow_deepening.py" $work "$root/nagi-fullbody-new-art-v3-parts" "$root/nagi-fullbody-new-art-v3/art"
if ($LASTEXITCODE) { throw 'Could not align the deep bow collar and rear hair.' }
& $Python "$PSScriptRoot/refine_bow_rise.py" $work "$root/nagi-fullbody-new-art-v3-parts" "$root/nagi-fullbody-new-art-v3/art"
if ($LASTEXITCODE) { throw 'Could not align the rising jaw and lapels.' }
# Instantiate the existing animation exporter with the new document identity.
$exporter=[IO.File]::ReadAllText("$prior/source/BowModel.java")
$exporter=$exporter.Replace('nagi-fullbody-new-art-v3-bow-rig-v1',$name).Replace('原画v3「お礼」v1','原画v3「お礼」v6')
[IO.File]::WriteAllText("$work/BowModel.java",$exporter)
& $Javac --release 17 -encoding UTF-8 -cp $classpath -d $work "$work/BowModel.java" `
    "$root/nagi-fullbody-new-art-v1/source/BuildNagi.java" "$root/nagi-fullbody-new-art-v3-greeting-rig-v8/source/NagiV3GreetingRig.java"
if ($LASTEXITCODE) { throw 'Could not compile the model exporter.' }
Push-Location -LiteralPath $work
try {
    & "$CubismApp/jre/bin/java.exe" '-Xmx3g' '-DlogsFilePath=.' '-DlogFilename=bow.log' `
      "-Djava.library.path=$CubismApp/dll64;$CubismApp/dll64/windows-amd64" `
      '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$classpath" nagi.BowModel
    if ($LASTEXITCODE) { throw 'Could not save the edited model and animation.' }
}
finally {
    Pop-Location
}
