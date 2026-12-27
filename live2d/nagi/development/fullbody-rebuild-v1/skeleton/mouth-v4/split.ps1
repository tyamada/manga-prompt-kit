Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/mouth-v4"
$records=foreach($i in 0,2,13,12){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $ids=@{0=@(57);2=@(186,186);13=@(70,71,72);12=@(67,68,69)}[$i]
 $angles=@{0=@(-45);2=@(90,-90);13=@(90,90,90);12=@(45,45,45)}[$i]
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
