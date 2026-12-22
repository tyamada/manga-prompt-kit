Add-Type -AssemblyName System.Drawing
$root=Join-Path $PSScriptRoot '../../artwork/bow-v1'
[void][IO.Directory]::CreateDirectory("$root/art")
foreach($tag in '013','024','037','058'){
 $file=[Drawing.Bitmap]::new("$root/F$tag.png")
 $width=[int][Math]::Floor($file.Width/4)
 for($n=0;$n -lt 4;$n++){
 $name=@('right90','right45','left45','left90')[$n]
 $part=$file.Clone([Drawing.Rectangle]::new($n*$width,0,$width,$file.Height),$file.PixelFormat)
 $part.Save("$root/art/F$tag-$name.png",[Drawing.Imaging.ImageFormat]::Png)
 $part.Dispose()
 }
 $file.Dispose()
}
