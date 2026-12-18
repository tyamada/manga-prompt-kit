param(
    [Parameter(Mandatory)][string]$CubismApp,
    [Parameter(Mandatory)][string]$Cmo195,
    [Parameter(Mandatory)][string]$Scratch,
    [string]$jdk='javac',
    [string]$py='python',
    [string]$ff='ffmpeg'
)
$ErrorActionPreference='Stop'
$cub=(Resolve-Path $CubismApp).Path
$s=$PSScriptRoot
$renderer=Join-Path $s '../../nagi-fullbody-new-art-v1/source/RenderComparison.java'
$cp="$cub/lib/*;$cub/lib/jogl/*"
if(Test-Path $Scratch){throw 'Use a new scratch directory outside the repository.'}
$u=(New-Item -ItemType Directory -Path $Scratch).FullName
Copy-Item -LiteralPath $Cmo195 -Destination "$u/v195.cmo3"
& $jdk -nowarn --release 17 -encoding UTF-8 -cp $cp -d $u "$s/FaceRig.java"
if($LASTEXITCODE){throw 'Rig compile'}
& $jdk --release 17 -encoding UTF-8 -cp "$cub/lib/Live2DCubismCore.jar" -d $u "$s/Follow.java" $renderer
if($LASTEXITCODE){exit 1}
Push-Location $u
try{
& "$cub/jre/bin/java.exe" '-Xmx9g' '-DlogsFilePath=.' '-DlogFilename=build.log' "-Djava.library.path=$cub/dll64;$cub/dll64/windows-amd64" '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$cp" nagi.FaceRig *> rig.log
$code=$LASTEXITCODE
Get-Content rig.log -Tail 10|ForEach-Object {$_.Substring(0,[Math]::Min(180,$_.Length))}
if($code){throw "Rig build failed. See rig.log"}
}finally{Pop-Location}
& $py -B "$s/package_rig.py" $u $cub
if($LASTEXITCODE){throw 'Package and continuity review'}
& $py -B "$s/review_rig.py" $u $cub $ff
if($LASTEXITCODE){throw 'Face review'}
& $py -B "$s/actions.py" $u $cub
if($LASTEXITCODE){throw 'Action review'}
