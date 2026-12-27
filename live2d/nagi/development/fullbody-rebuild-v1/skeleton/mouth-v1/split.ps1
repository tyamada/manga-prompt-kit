Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/mouth-v1"
$rows=@(Import-Csv "$a/front.csv")
$groups=@(@(54,41,58),@(70,71,72),@(182,186),@(42,55,56,57),@(67,68,69),@(73,74,75),@(76,77,78))
$records=foreach($i in 0..6){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $n=$groups[$i].Count

 foreach($j in 0..($groups[$i].Count-1)){
  $id='N'+$groups[$i][$j].ToString('D4')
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
if($records.Count -ne 84){throw 'count'}
$records|Export-Csv "$a/crops.csv" -NoTypeInformation -Encoding utf8
