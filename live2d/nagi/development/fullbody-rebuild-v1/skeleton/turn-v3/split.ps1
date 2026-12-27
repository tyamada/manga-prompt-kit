Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/turn-v3"
foreach($r in Import-Csv "$PSScriptRoot/cuts.csv"){
 $b=[Drawing.Bitmap]::new("$a/sheet$($r.sheet).png")
 $tile=$b.Clone([Drawing.Rectangle]::new([int]$r.left,0,([int]$r.right-[int]$r.left),$b.Height),$b.PixelFormat)
 $tile.Save("$a/art/$($r.id)-$($r.angle).png",[Drawing.Imaging.ImageFormat]::Png)
 $tile.Dispose();$b.Dispose()
}
