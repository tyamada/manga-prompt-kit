Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/turn-v2"
$rows=@(Import-Csv "$a/../turn-v1/front.csv")
$groups=@(@(1,2,3),@(4,5,6),@(8,11,12),@(13,14,15,16),@(18,19,20),@(21,22,23),@(25,26,28),@(29,30,31),@(32,33,34,35),@(7),@(24))
$records=foreach($i in 0..10){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $n=$groups[$i].Count
 if($i -eq 9){$n=2}
 foreach($j in 0..($groups[$i].Count-1)){
  $id=$rows[$groups[$i][$j]].id
  foreach($k in 0..3){
   $angle=@(90,45,-45,-90)[$k]
   $x=[int]($b.Width*$k/4);$y=[int]($b.Height*$j/$n)
   $w=[int]($b.Width*($k+1)/4)-$x;$h=[int]($b.Height*($j+1)/$n)-$y
   $tile=$b.Clone([Drawing.Rectangle]::new($x,$y,$w,$h),$b.PixelFormat)
   $tile.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $tile.Dispose()
   [pscustomobject]@{id=$id;angle=$angle;sheet=$i;row=$j;column=$k;x=$x;y=$y;width=$w;height=$h;factor=($b.Width/480)}
  }
 }
 $b.Dispose()
}
if($records.Count -ne 124){throw 'count'}
$records|Export-Csv "$a/crops.csv" -NoTypeInformation -Encoding utf8
