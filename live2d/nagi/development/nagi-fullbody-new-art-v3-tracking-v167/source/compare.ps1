param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30')
$filter=@()
foreach($i in 0,1){
  $v=166+$i
  $filter+="[${i}:v]split=2[a$i][b$i]"
  $filter+="[a$i]crop=480:960:36:0,scale=360:720[full$i]"
  $filter+="[b$i]crop=252:420:42:158,scale=360:600,pad=360:720:0:60:color=0xf4f5f9[detail$i]"
  $filter+="[full$i][detail$i]hstack,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$v':fontsize=30:fontcolor=0x263252:x=398:y=14[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=719:y=0:w=2:h=720:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -i "$Base/compare/continuity-v166.rgb" @raw -i "$Work/compare/continuity-v167.rgb" -filter_complex ($filter -join ';') -map '[out]' -frames:v 105 -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart "$preview/v166-v167-wave.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
