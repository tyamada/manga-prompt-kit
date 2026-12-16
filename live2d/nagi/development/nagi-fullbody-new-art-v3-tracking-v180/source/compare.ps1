param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30')
$enc=@('-frames:v','97','-c:v','libx264','-crf','12','-pix_fmt','yuv420p','-movflags','+faststart')
foreach($type in 'turn','continuity'){
  $seek=@()
  $file='turn-v180.mp4'
  if($type -eq 'continuity'){$seek=@('-ss','13.266666667');$file='turn-continuity-v180.mp4'}
  & ffmpeg -loglevel error -y @raw @seek -i "$Work/compare/$type-v180.rgb" -vf 'crop=320:384:160:0,scale=640:768:flags=lanczos' @enc "$preview/$file"
  if($LASTEXITCODE){throw 'Turn preview failed'}
}
$filter=@()
foreach($i in 0,1){
  $version=179+$i
  $filter+="[$($i):v]crop=240:288:200:16,scale=600:720:flags=lanczos,pad=600:774:0:54:color=0xe6edf5,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$version    F%{n}':fontsize=28:fontcolor=0x263252:x=24:y=13[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=599:y=0:w=2:h=774:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -i "$Work/compare/turn-v179.rgb" @raw -i "$Work/compare/turn-v180.rgb" -filter_complex ($filter -join ';') -map '[out]' @enc "$preview/v179-v180-turn.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
& ffmpeg -loglevel error -y @raw -ss 13.266666667 -i "$Base/compare/continuity-v179.rgb" @raw -ss 13.266666667 -i "$Work/compare/continuity-v180.rgb" -filter_complex ($filter -join ';') -map '[out]' @enc "$preview/v179-v180-turn-continuity.mp4"
if($LASTEXITCODE){throw 'Continuity comparison failed'}
foreach($file in Get-ChildItem "$preview/*turn*.mp4"){
  $count=& ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $file.FullName
  if($count -ne '97'){throw $file.Name}
}
