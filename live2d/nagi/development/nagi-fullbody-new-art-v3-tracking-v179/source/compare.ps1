param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30','-ss','16.8')
$enc=@('-frames:v','63','-c:v','libx264','-crf','12','-pix_fmt','yuv420p','-movflags','+faststart')
& ffmpeg -loglevel error -y @raw -i "$Work/compare/continuity-v179.rgb" -vf 'crop=320:384:160:0,scale=640:768:flags=lanczos' @enc "$preview/mouth-v179.mp4"
if($LASTEXITCODE){throw 'Mouth preview failed'}
$filter=@()
foreach($i in 0,1){
  $version=178+$i
  $filter+="[$($i):v]crop=120:96:262:104,scale=600:480:flags=lanczos,pad=600:534:0:54:color=0xe6edf5,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$version    F%{n}':fontsize=28:fontcolor=0x263252:x=24:y=13[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=599:y=0:w=2:h=774:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -i "$Base/compare/continuity-v178.rgb" @raw -i "$Work/compare/continuity-v179.rgb" -filter_complex ($filter -join ';') -map '[out]' @enc "$preview/v178-v179-mouth.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
foreach($file in Get-ChildItem "$preview/*.mp4"){
  $count=& ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $file.FullName
  if($count -ne '63'){throw $file.Name}
}
