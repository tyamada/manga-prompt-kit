param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30','-ss','9.566666667')
$enc=@('-frames:v','103','-c:v','libx264','-crf','12','-pix_fmt','yuv420p','-movflags','+faststart')
& ffmpeg -loglevel error -y @raw -i "$Work/compare/continuity-v175.rgb" @enc "$preview/shift-v175.mp4"
if($LASTEXITCODE){throw 'Shift video failed'}
$filter=@()
foreach($i in 0,1){
  $version=174+$i
  $filter+="[$($i):v]crop=400:448:120:164,scale=600:672:flags=lanczos,pad=600:730:0:58:color=0xe6edf5,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$version    F%{n}':fontsize=28:fontcolor=0x263252:x=24:y=15[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=599:y=0:w=2:h=730:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -i "$Base/compare/continuity-v174.rgb" @raw -i "$Work/compare/continuity-v175.rgb" -filter_complex ($filter -join ';') -map '[out]' @enc "$preview/v174-v175-shift.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
foreach($file in Get-ChildItem "$preview/*.mp4"){
  $count=& ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $file.FullName
  if($count -ne '103'){throw $file.Name}
}
