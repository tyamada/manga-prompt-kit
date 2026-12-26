Add-Type -AssemblyName System.Drawing
$root=Join-Path $PSScriptRoot '../../artwork/bow-v6'
[void][IO.Directory]::CreateDirectory("$root/art")
$ids='N0005','N0217','N0271','N0014','N0223','N0016','N0017','N0224'
$pos=0
$log=foreach($i in 0..3){
 $file=[Drawing.Bitmap]::new("$root/sheet$i.png")
 $n=if($i -eq 0){3}else{2}
 foreach($j in 0..($n-1)){

  if(($i -eq 1 -and $j -eq 1)){continue}
  $id=$ids[$pos++]
  foreach($k in 0..3){
   $angle=@(90,45,-45,-90)[$k]
   if(($id -in 'N0017','N0224' -and [math]::Abs($angle) -eq 90) -or $id -eq 'N0016'){continue}
   $x=[int]($file.Width*$k/4);$y=[int]($file.Height*$j/$n)
   $rect=[Drawing.Rectangle]::new(($x+4),($y+1),([int]($file.Width*($k+1)/4)-$x-8),([int]($file.Height*($j+1)/$n)-$y-2))
   $part=$file.Clone($rect,$file.PixelFormat)
   $part.Save("$root/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $part.Dispose()
   [pscustomobject]@{id=$id;angle=$angle;sheet=$i;x=$rect.X;y=$rect.Y;width=$rect.Width;height=$rect.Height}
  }
 }
 $file.Dispose()
}
$log|Export-Csv "$root/crops.csv" -NoTypeInformation
