# Windows, Cubism Editor 5.3, JDK 17+, Python with numpy and Pillow.
param(
    [Parameter(Mandatory)][string]$CubismApp,
    [Parameter(Mandatory)][string]$Cmo184,
    [Parameter(Mandatory)][string]$Cmo195,
    [Parameter(Mandatory)][string]$Scratch,
    [string]$jdk='javac',
    [string]$py='python'
)
$ErrorActionPreference='Stop'
$cub=(Resolve-Path $CubismApp).Path
$s=$PSScriptRoot
$renderer=Join-Path $s '../../nagi-fullbody-new-art-v1/source/RenderComparison.java'
$cp="$cub/lib/*;$cub/lib/jogl/*"
if(Test-Path $Scratch){throw 'Use a new scratch directory outside the repository.'}
$u=(New-Item -ItemType Directory -Path $Scratch).FullName
& $jdk -nowarn --release 17 -encoding UTF-8 -cp $cp -d $u "$s/Probe.java"
if($LASTEXITCODE){throw 'Probe compile'}
& $jdk --release 17 -encoding UTF-8 -cp "$cub/lib/Live2DCubismCore.jar" -d $u "$s/Inspect.java" $renderer
if($LASTEXITCODE){throw 'Core compile'}
foreach($num in 184,195){
    $from=if($num -eq 184){$Cmo184}else{$Cmo195}
    Copy-Item -LiteralPath $from -Destination "$u/v$num.cmo3"
    $variants=if($num -eq 184){'base:1,1','noLead:0,1','leadWide:12,1','noDepth:1,0','bothWide:12,12','noBoth:0,0','depthWide:1,12'}else{'base:1,1,1','firstTwo:12,12,1','allWide:12,12,12','noAll:0,0,0'}
    foreach($variant in $variants){
        $label="v$num-"+$variant.Split(':')[0]
        Push-Location $u
        try{
            & "$cub/jre/bin/java.exe" '-Xmx8g' '-DlogsFilePath=.' '-DlogFilename=probe.log' "-Djava.library.path=$cub/dll64;$cub/dll64/windows-amd64" '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$cp" nagi.Probe "v$num.cmo3" "v$num-$variant" *> "$label.log"
            if($LASTEXITCODE){Get-Content "$label.log" -Tail 12;throw "failed $num"}
        }finally{Pop-Location}
    }
}
& $py -B "$s/check.py" $u $cub
if($LASTEXITCODE){throw 'Core check'}
