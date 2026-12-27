Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/mouth-v6"
$records=foreach($i in 0,9,2,7){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $ids=@{0=@(57);9=@(186);2=@(78);7=@(70,71,72)}[$i]
 $angles=@{0=@(45);9=@(-45);2=@(-90);7=@(-90,-90,-90)}[$i]
 foreach($j in 0..($ids.Count-1)){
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
