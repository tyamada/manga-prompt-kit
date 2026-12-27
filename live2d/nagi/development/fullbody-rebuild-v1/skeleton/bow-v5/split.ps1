Add-Type -AssemblyName System.Drawing
$root=Join-Path $PSScriptRoot '../../artwork/bow-v5'
[void][IO.Directory]::CreateDirectory("$root/art")
$ids='N0006','N0218','N0014','N0007'
$pos=0
$log=foreach($i in 0..2){
 $file=[Drawing.Bitmap]::new("$root/sheet$i.png")
 $n=if($i -eq 0){2}else{1}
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
