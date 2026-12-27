Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/shift-v1"
foreach($i in 0,1){
 $f=@('028','068')[$i]
 foreach($j in 0..3){
  $name=@('right90','right45','left45','left90')[$j]
  $file='sheet';$x=314*$j;$y=627*$i;$w=310;$h=627
  if($j -in 1,2){$file='diagonal';$x=443*($i*2+$j-1);$y=0;$w=443;$h=887}
  $im=[Drawing.Bitmap]::new("$a/$file.png")
  $part=$im.Clone([Drawing.Rectangle]::new($x,$y,$w,$h),$im.PixelFormat)
  $part.Save("$a/art/F$f-$name.png",[Drawing.Imaging.ImageFormat]::Png)
  $part.Dispose();$im.Dispose()
 }
}
