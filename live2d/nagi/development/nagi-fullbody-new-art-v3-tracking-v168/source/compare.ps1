param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30')
$filter=@()
foreach($i in 0,1){
  $v=167+$i
  $filter+="[${i}:v]split=2[a$i][b$i]"
  $filter+="[a$i]crop=480:960:36:0,scale=360:720[full$i]"
  $filter+="[b$i]crop=270:450:26:148,scale=360:600,pad=360:720:0:60:color=0xf4f5f9[detail$i]"
  $filter+="[full$i][detail$i]hstack,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$v':fontsize=30:fontcolor=0x263252:x=398:y=14[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=719:y=0:w=2:h=720:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -i "$Base/compare/continuity-v167.rgb" @raw -i "$Work/compare/continuity-v168.rgb" -filter_complex ($filter -join ';') -map '[out]' -frames:v 105 -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart "$preview/v167-v168-wave.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
# Pair the same uncompressed Core crops at all fourteen reference frames.
$select="select='eq(n,17)+eq(n,21)+eq(n,28)+eq(n,39)+eq(n,46)+eq(n,49)+eq(n,54)+eq(n,59)+eq(n,62)+eq(n,65)+eq(n,67)+eq(n,68)+eq(n,75)+eq(n,89)'"
$pair="[0:v]$select,crop=260:400:28:170[l];[1:v]$select,crop=260:400:28:170[r];[l][r]hstack,scale=416:320,drawbox=x=207:y=0:w=2:h=320:color=0xbac6d4:t=fill"
$times=@('0.567','0.700','0.942','1.292','1.525','1.642','1.783','1.950','2.075','2.158','2.217','2.250','2.500','2.967')
$pair+=',pad=iw:ih+36:0:36:color=0xe7edf4,tile=2x7:padding=8:margin=8:color=white'
foreach($j in 0..13){
    $x=8+424*($j%2)
    $y=16+364*[math]::Floor($j/2)
    $pair+=",drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='$($times[$j]) s        v167                                   v168':fontsize=16:fontcolor=0x263252:x=$($x+10):y=$y"
}

& ffmpeg -loglevel error -y @raw -i "$Base/compare/continuity-v167.rgb" @raw -i "$Work/compare/continuity-v168.rgb" -filter_complex $pair -frames:v 1 "$preview/wave-14-pairs.png"
if($LASTEXITCODE){throw 'Contact sheet failed'}
