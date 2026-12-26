Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/shift-v2"
$rows=@(Import-Csv "$a/../shift-v1/front.csv"|Where-Object id -notin N0278,N0280,N0282)
$log=foreach($i in 0..11){
 $src=[Drawing.Bitmap]::new("$a/sheet$i.png")
 $n=if($i -eq 11){2}else{3}
 foreach($j in 0..($n-1)){
  $r=$rows[3*$i+$j];$id=$r.id
  foreach($k in 0..3){
   $angle=@(90,45,-45,-90)[$k]
   $x=[int]($src.Width*$k/4);$y=[int]($src.Height*$j/$n)
   $rect=[Drawing.Rectangle]::new($x,$y,([int]($src.Width*($k+1)/4)-$x),([int]($src.Height*($j+1)/$n)-$y))
   $part=$src.Clone($rect,$src.PixelFormat)
   $part.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $part.Dispose()
   [pscustomobject]@{id=$id;frame=$r.frame;angle=$angle;sheet=$i;x=$x;y=$y;width=$rect.Width;height=$rect.Height}
  }
 }
 $src.Dispose()
}
$log|Export-Csv "$a/crops.csv" -NoTypeInformation
