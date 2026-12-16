param([string]$Base,[string]$Work)
$ErrorActionPreference='Stop'
$preview=Join-Path $PSScriptRoot '../preview'
$raw=@('-f','rawvideo','-pix_fmt','rgb24','-s','640x960','-r','30')
$filter=@()
foreach($i in 0,1){
  $v=169+$i
  $filter+="[${i}:v]split=2[a$i][b$i]"
  $filter+="[a$i]crop=480:960:36:0,scale=360:720[full$i]"
  $filter+="[b$i]crop=216:450:102:148,scale=342:712,pad=360:720:9:4:color=0xf4f5f9[detail$i]"
  $filter+="[full$i][detail$i]hstack,drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='v$v':fontsize=30:fontcolor=0x263252:x=378:y=14[p$i]"
}
$filter+='[p0][p1]hstack,drawbox=x=719:y=0:w=2:h=720:color=0xbac6d4:t=fill[out]'
& ffmpeg -loglevel error -y @raw -ss 3.300 -i "$Base/compare/continuity-v169.rgb" @raw -ss 3.300 -i "$Work/compare/continuity-v170.rgb" -filter_complex ($filter -join ';') -map '[out]' -frames:v 99 -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart "$preview/v169-v170-explain.mp4"
if($LASTEXITCODE){throw 'Comparison failed'}
# Pair the same uncompressed Core crops at all 21 reference frames.
$select="select='eq(n,9)+eq(n,12)+eq(n,14)+eq(n,17)+eq(n,23)+eq(n,36)+eq(n,40)+eq(n,46)+eq(n,49)+eq(n,52)+eq(n,55)+eq(n,57)+eq(n,60)+eq(n,63)+eq(n,66)+eq(n,72)+eq(n,75)+eq(n,78)+eq(n,81)+eq(n,84)+eq(n,87)'"
$pair="[0:v]$select,crop=208:400:94:184[l];[1:v]$select,crop=208:400:94:184[r];[l][r]hstack,scale=416:320,drawbox=x=207:y=0:w=2:h=320:color=0xbac6d4:t=fill"
$times=@('0.300','0.400','0.467','0.567','0.767','1.200','1.333','1.533','1.633','1.733','1.833','1.900','2.000','2.100','2.200','2.400','2.500','2.600','2.700','2.800','2.900')
$pair+=',pad=iw:ih+36:0:36:color=0xe7edf4,tile=3x7:padding=8:margin=8:color=white'
foreach($j in 0..20){
    $x=8+424*($j%3)
    $y=16+364*[math]::Floor($j/3)
    $pair+=",drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='$($times[$j]) s        v169                                   v170':fontsize=16:fontcolor=0x263252:x=$($x+10):y=$y"
}

& ffmpeg -loglevel error -y @raw -ss 3.300 -i "$Base/compare/continuity-v169.rgb" @raw -ss 3.300 -i "$Work/compare/continuity-v170.rgb" -filter_complex $pair -frames:v 1 "$preview/explain-21-pairs.png"
if($LASTEXITCODE){throw 'Contact sheet failed'}
