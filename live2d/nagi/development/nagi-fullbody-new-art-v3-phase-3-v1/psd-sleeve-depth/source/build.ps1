param(
    [Parameter(Mandatory)][string]$CubismApp,
    [Parameter(Mandatory)][string]$Scratch,
    [string]$jdk='javac',[string]$py='python',[string]$ff='ffmpeg'
)
$ErrorActionPreference='Stop'
$cub=(Resolve-Path $CubismApp).Path
$src=$PSScriptRoot
$common=Join-Path $src '../../../nagi-fullbody-new-art-v1/source'
$b=Join-Path $common 'BuildNagi.java'
$rendererBase=Join-Path $common 'RenderComparison.java'
$cp="$cub/lib/*;$cub/lib/jogl/*"
if(Test-Path $Scratch){throw 'Specify a fresh directory outside the repository.'}
$temp=(New-Item -ItemType Directory -Path $Scratch).FullName
$renderer=Join-Path $temp 'RenderComparison.java'
[IO.File]::WriteAllText($renderer,[IO.File]::ReadAllText($rendererBase).Replace('H = 960','H = 1024'),[Text.UTF8Encoding]::new($false))
& $jdk --release 17 -nowarn -encoding UTF-8 -cp $cp -d $temp $b "$src/PsdRig.java"
if($LASTEXITCODE){throw 'Model compile'}
& $jdk --release 17 -encoding UTF-8 -cp "$cub/lib/Live2DCubismCore.jar" -d $temp $renderer
if($LASTEXITCODE){throw 'Renderer compile'}
& $py -B "$src/extract.py" $temp
if($LASTEXITCODE){throw 'Artwork generation'}
Push-Location $temp
try{
& "$cub/jre/bin/java.exe" '-Xmx4g' '-DlogsFilePath=.' '-DlogFilename=make.log' "-Djava.library.path=$cub/dll64;$cub/dll64/windows-amd64" '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$cp" nagi.PsdRig *> rig.log
$code=$LASTEXITCODE
Get-Content rig.log -Tail 9|ForEach-Object {$_.Substring(0,[Math]::Min(140,$_.Length))}
if($code -or (Select-String -Path rig.log -Pattern 'java.lang.NullPointerException' -Quiet)){throw 'See rig.log'}
}finally{Pop-Location}
& $py -B "$src/motions.py" $temp
if($LASTEXITCODE){throw 'Motion export'}
& $py -B "$src/review.py" $temp $cub $ff
if($LASTEXITCODE){throw 'Review'}

& $py -B "$src/angles.py" $temp $cub
if($LASTEXITCODE){throw 'Angle review'}
& $py -B "$src/sample.py" $temp $cub
if($LASTEXITCODE){throw 'Samples'}
& $py -B "$src/audit.py" $temp $cub $jdk
if($LASTEXITCODE){throw 'PSD and Core comparison'}
Copy-Item "$temp/nagi-phase3-v1-sleeve-depth.cmo3" "$src/../nagi-phase3-v1-sleeve-depth.cmo3" -Force
