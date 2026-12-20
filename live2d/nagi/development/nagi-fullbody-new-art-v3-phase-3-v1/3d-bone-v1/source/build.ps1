param(
    [Parameter(Mandatory)][string]$CubismApp,
    [Parameter(Mandatory)][string]$Scratch,
    [string]$jdk='javac',[string]$py='python',[string]$ff='ffmpeg'
)
$ErrorActionPreference='Stop'
$cub=(Resolve-Path $CubismApp).Path
$src=$PSScriptRoot
& "$src/compile.ps1" -CubismApp $cub -Scratch $Scratch -jdk $jdk -py $py -ff $ff
$temp=(Resolve-Path $Scratch).Path
& $py -B "$src/drive.py" $temp
if($LASTEXITCODE){throw 'Motion export'}
& $py -B "$src/check.py" $temp $cub
if($LASTEXITCODE){throw 'Rest and bow checks'}
& $py -B "$src/review.py" $temp $cub $ff
if($LASTEXITCODE){throw 'Video review'}
