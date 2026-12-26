Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/mouth-v2"

$groups=@(@(54,41,58),@(70,71,72),@(182,186),@(42,55,56,57),@(67,68,69),@(73,74,75),@(76,77,78))
$groups+=,@(78)
$records=foreach($i in @(0,2,5,6,7)){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $n=$groups[$i].Count

 foreach($j in 0..($groups[$i].Count-1)){
  $id='N'+$groups[$i][$j].ToString('D4')
  foreach($k in 0..3){
   $angle=@(90,45,-45,-90)[$k]
   if($i -eq 0 -and (($k -in 0,3 -and $j -eq 0) -or $j -eq 1)){continue}
   if($i -eq 6 -and $j -eq 2){continue}
   if($i -eq 2 -and ($k -in 0,3 -or $j -eq 0)){continue}
   $x=[int]($b.Width*$k/4);$y=[int]($b.Height*$j/$n)
   $w=[int]($b.Width*($k+1)/4)-$x;$h=[int]($b.Height*($j+1)/$n)-$y
   if($i -eq 2){$w=[int]($b.Width/2);$h=$b.Height;$x=($k-1)*$w;$y=0}
   $tile=$b.Clone([Drawing.Rectangle]::new($x,$y,$w,$h),$b.PixelFormat)
   $tile.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $tile.Dispose()
   [pscustomobject]@{id=$id;angle=$angle;sheet=$i;row=$j;column=$k;x=$x;y=$y;width=$w;height=$h;factor=($b.Width/480)}
  }
 }
 $b.Dispose()
}
if($records.Count -ne 32){throw 'count'}
$records|Export-Csv "$a/crops.csv" -NoTypeInformation -Encoding utf8
