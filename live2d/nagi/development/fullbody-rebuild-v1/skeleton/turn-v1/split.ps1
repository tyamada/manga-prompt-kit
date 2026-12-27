Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/turn-v1"
$log=foreach($i in 0..3){
 $sheet=@(3,4,1,6)[$i]
 $id=@('N0157','N0158','N0164','N0172')[$i]
 $src=[Drawing.Bitmap]::new("$a/sheet$sheet.png")
 foreach($j in 0..3){
  $angle=@(90,45,-45,-90)[$j]
  $rect=[Drawing.Rectangle]::new(($j*543),0,543,724)
  $part=$src.Clone($rect,$src.PixelFormat)
  $part.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
  $part.Dispose()
  [pscustomobject]@{id=$id;angle=$angle;sheet=$sheet;x=$rect.X;y=0;width=543;height=724}
 }
 $src.Dispose()
}
$log|Export-Csv "$a/crops.csv" -NoTypeInformation
