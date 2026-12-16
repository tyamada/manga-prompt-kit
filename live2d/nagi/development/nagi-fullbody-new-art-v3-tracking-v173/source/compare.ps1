param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30','-ss','6.600')
$enc=@('-frames:v','81','-c:v','libx264','-crf','12','-pix_fmt','yuv420p','-movflags','+faststart')
& ffmpeg -loglevel error -y @raw -i "$Work/compare/continuity-v173.rgb" @enc "$preview/bow-v173.mp4"
if($LASTEXITCODE){throw 'Bow video failed'}
$filter=@()
foreach($i in 0,1){
  $version=172+$i
  $filter+="[$($i):v]crop=400:448:120:164,scale=600:672:flags=lanczos,pad=600:730:0:58:color=0xe6edf5,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$version    F%{n}':fontsize=28:fontcolor=0x263252:x=24:y=15[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=599:y=0:w=2:h=730:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -i "$Base/compare/continuity-v172.rgb" @raw -i "$Work/compare/continuity-v173.rgb" -filter_complex ($filter -join ';') -map '[out]' @enc "$preview/v172-v173-bow.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
foreach($file in Get-ChildItem "$preview/*.mp4" -Exclude detail-slow.mp4){
  $count=& ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $file.FullName
  if($count -ne '81'){throw $file.Name}
}
# Retain original frame counters when playing the three detail ranges at 1/4 speed.
& ffmpeg -v error -y -i "$preview/v172-v173-bow.mp4" -vf "select='between(n,2,13)+between(n,46,54)+between(n,59,70)',setpts=4*N/(30*TB),tpad=stop_mode=clone:stop_duration=0.2,fps=30" -frames:v 132 -c:v libx264 -crf 12 -pix_fmt yuv420p -movflags +faststart "$preview/detail-slow.mp4"
if($LASTEXITCODE){throw 'Slow comparison failed'}
$count=& ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$preview/detail-slow.mp4"
if($count -ne '132'){throw 'Slow frame count'}
