Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/wave-v1"
foreach($i in 1..4){
 $b=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $f=@(8,29,46,51)[$i-1]
 foreach($j in 0..3){
  $x=[int]($b.Width*$j/4)
  $w=[int]($b.Width*($j+1)/4)-$x
  $tile=$b.Clone([Drawing.Rectangle]::new($x,0,$w,$b.Height),$b.PixelFormat)
  $tile.Save(("$a/art/F{0:D3}-{1}.png" -f $f,@('right90','right45','left45','left90')[$j]),[Drawing.Imaging.ImageFormat]::Png)
  $tile.Dispose()
 }
 $b.Dispose()
}
