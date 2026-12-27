Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/mouth-v5"
$records=foreach($i in 4,1,8,9,11){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $ids=@{4=@(42);1=@(73);9=@(70,71,72);8=@(73,74,75);11=@(73,74,75)}[$i]
 $angles=@{4=@(-45);1=@(45);9=@(90,90,90);8=@(90,90,90);11=@(90,90,90)}[$i]
 foreach($j in 0..($ids.Count-1)){
  if(($i -eq 8 -and $j -eq 1) -or ($i -eq 11 -and $j -ne 1)){continue}
  $id='N'+$ids[$j].ToString('D4')
  $angle=$angles[$j]
  $x=[int]($b.Width*$j/$ids.Count)
  $w=[int]($b.Width*($j+1)/$ids.Count)-$x
  $tile=$b.Clone([Drawing.Rectangle]::new($x,0,$w,$b.Height),$b.PixelFormat)
  $tile.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
  $tile.Dispose()
  [pscustomobject]@{id=$id;angle=$angle;sheet=$i;x=$x;width=$w;height=$b.Height}
 }
 $b.Dispose()
}
$records|Export-Csv "$a/crops.csv" -NoTypeInformation -Encoding utf8
