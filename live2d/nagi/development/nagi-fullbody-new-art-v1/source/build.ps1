param(
    [Parameter(Mandatory=$true)][string]$BuildDirectory,
    [Parameter(Mandatory=$true)][string]$Javac,
    [string]$Python = 'python',
    [string]$CubismApp = 'C:/Program Files/Live2D Cubism 5.3/app'
)
$ErrorActionPreference = 'Stop'
$sourceDirectory = $PSScriptRoot
$workingDirectory = New-Item -ItemType Directory -Force -Path $BuildDirectory
$classpath = "$CubismApp/lib/*;$CubismApp/lib/jogl/*"

& $Python "$sourceDirectory/register_art.py"
if ($LASTEXITCODE -ne 0) { throw 'Art registration failed.' }
& $Python "$sourceDirectory/cut_parts.py" $workingDirectory.FullName
if ($LASTEXITCODE -ne 0) { throw 'PSD and sprite preparation failed.' }

Push-Location -LiteralPath $workingDirectory.FullName
try {
    & $Javac --release 17 -encoding UTF-8 -cp $classpath -d . "$sourceDirectory/BuildNagi.java" "$sourceDirectory/RenderComparison.java"
    if ($LASTEXITCODE -ne 0) { throw 'Compilation failed.' }
    & "$CubismApp/jre/bin/java.exe" '-Xmx3g' '-DlogsFilePath=.' '-DlogFilename=nagi-log.txt' `
        "-Djava.library.path=$CubismApp/dll64;$CubismApp/dll64/windows-amd64" `
        '-Djogamp.gluegen.UseTempJarCache=false' -cp ".;$classpath" nagi.BuildNagi
    if ($LASTEXITCODE -ne 0) { throw 'Cubism model export failed.' }
    & $Python "$sourceDirectory/package_runtime.py" $workingDirectory.FullName
    if ($LASTEXITCODE -ne 0) { throw 'Runtime packaging failed.' }
}
finally {
    Pop-Location
}
