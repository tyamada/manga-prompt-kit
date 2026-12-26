Add-Type -AssemblyName System.Drawing
$root=Join-Path $PSScriptRoot '../../artwork/bow-v2'
[void][IO.Directory]::CreateDirectory("$root/art")
$file=[Drawing.Bitmap]::new("$root/return.png")
$file.Width
$file.Height
foreach($row in 0..3){
 if($row -eq 0){$file.Dispose();$file=[Drawing.Bitmap]::new("$root/revised.png")}
 if($row -eq 2){$file.Dispose();$file=[Drawing.Bitmap]::new("$root/return.png")}
 foreach($col in 0..3){
 $name=@('N0015','N0139','N0223','N0016')[$row]
 $a=@(90,45,-45,-90)[$col]
 $x=[math]::Round($file.Width*$col/4)
 $y=@(0,543,627,941,1254)
 if($row -lt 2){$y=@(0,543,1086)}
 $part=$file.Clone([Drawing.Rectangle]::new($x,$y[$row],([math]::Round($file.Width*($col+1)/4)-$x),($y[$row+1]-$y[$row])),$file.PixelFormat)
 $part.Save("$root/art/$name-$a.png",[Drawing.Imaging.ImageFormat]::Png)
 $part.Dispose()
 }
}
$file.Dispose()
