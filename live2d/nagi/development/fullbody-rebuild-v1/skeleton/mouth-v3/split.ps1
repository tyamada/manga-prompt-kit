Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/mouth-v3"
$records=foreach($i in 0,1,3,4){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $id=@('N0075','N0182','','N0186','N0182')[$i]
 $angles=@(-45)
 if($i -in 1,4){$angles=@(45,-45)}
 if($i -eq 3){$angles=@(90,-90)}
 $w=[int]($b.Width/$angles.Count)
 foreach($angle in $angles){
  if(($i -eq 1 -and $angle -eq -45) -or ($i -eq 4 -and $angle -eq 45)){continue}
  $x=$angles.IndexOf($angle)*$w
  $tile=$b.Clone([Drawing.Rectangle]::new($x,0,$w,$b.Height),$b.PixelFormat)
  $tile.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
  $tile.Dispose()
  [pscustomobject]@{id=$id;angle=$angle;sheet=$i;x=$x;width=$w;height=$b.Height}
 }
 $b.Dispose()
}
$records|Export-Csv "$a/crops.csv" -NoTypeInformation -Encoding utf8
