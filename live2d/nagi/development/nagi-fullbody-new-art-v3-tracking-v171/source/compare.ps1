param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30')
$filter=@()
foreach($i in 0,1){
  $v=170+$i
  $filter+="[${i}:v]split=2[a$i][b$i]"
  $filter+="[a$i]crop=480:960:36:0,scale=360:720[full$i]"
  $filter+="[b$i]crop=216:450:102:148,scale=342:712,pad=360:720:9:4:color=0xf4f5f9[detail$i]"
  $filter+="[full$i][detail$i]hstack,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$v':fontsize=30:fontcolor=0x263252:x=378:y=14[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=719:y=0:w=2:h=720:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -ss 3.300 -i "$Base/compare/continuity-v170.rgb" @raw -ss 3.300 -i "$Work/compare/continuity-v171.rgb" -filter_complex ($filter -join ';') -map '[out]' -frames:v 99 -c:v libx264 -crf 12 -pix_fmt yuv420p -movflags +faststart "$preview/v170-v171-explain.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
# Four times slower, retaining the original zero-based video frame label.
$filter=@()
foreach($i in 0,1){
  $v=170+$i
  $filter+="[$($i):v]crop=160:200:112:276,scale=560:700:flags=lanczos,pad=560:766:0:66:color=0xe6edf5,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$v    F%{n}':fontsize=28:fontcolor=0x263252:x=24:y=17[d$i]"
}
$filter+="[d0][d1]hstack,drawbox=x=559:y=0:w=2:h=766:color=0xbac6d4:t=fill,select='between(n,20,49)',setpts=4*N/(30*TB),fps=30[out]"
& ffmpeg -loglevel error -y @raw -ss 3.300 -i "$Base/compare/continuity-v170.rgb" @raw -ss 3.300 -i "$Work/compare/continuity-v171.rgb" -filter_complex ($filter -join ';') -map '[out]' -frames:v 120 -c:v libx264 -crf 13 -pix_fmt yuv420p -movflags +faststart "$preview/hand-slow.mp4"
if($LASTEXITCODE){throw 'Slow comparison failed'}
