Add-Type -AssemblyName System.Drawing
$root=Join-Path $PSScriptRoot '../../artwork/bow-v4'
[void][IO.Directory]::CreateDirectory("$root/art")
$ids='N0006','N0218','N0007','N0138','N0184','N0221','N0012','N0013','N0222','N0273','N0014','N0015','N0139','N0223','N0016'
$pos=0
$log=foreach($i in 0..3){
 $file=[Drawing.Bitmap]::new("$root/sheet$i.png")
 $n=if($i -eq 0){3}else{4}
 foreach($j in 0..($n-1)){
  $id=$ids[$pos++]
  foreach($k in 0..3){
   $angle=@(90,45,-45,-90)[$k]
   $x=[int]($file.Width*$k/4);$y=[int]($file.Height*$j/$n)
   $rect=[Drawing.Rectangle]::new(($x+4),($y+3),([int]($file.Width*($k+1)/4)-$x-8),([int]($file.Height*($j+1)/$n)-$y-6))
   $part=$file.Clone($rect,$file.PixelFormat)
   $part.Save("$root/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $part.Dispose()
   [pscustomobject]@{id=$id;angle=$angle;sheet=$i;x=$rect.X;y=$rect.Y;width=$rect.Width;height=$rect.Height}
  }
 }
 $file.Dispose()
}
$log|Export-Csv "$root/crops.csv" -NoTypeInformation
