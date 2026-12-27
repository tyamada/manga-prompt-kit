Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/shift-v3"
$rows=@(Import-Csv "$a/../shift-v1/front.csv"|Where-Object id -notin N0278,N0280,N0282)
$log=foreach($i in 0..3){
 if($i -eq 3){$r=$rows[8];$id=$r.id;$src=[Drawing.Bitmap]::new("$a/sheet4.png")}else{
 $src=[Drawing.Bitmap]::new("$a/sheet$i.png")
 }
 $n=3
 foreach($j in 0..($n-1)){
  if(($i -eq 2 -and $j -ne 1)){continue}
  if($i -eq 3 -and $j -gt 0){continue}
  if($i -ne 3){$r=$rows[@(9,10,11,12,13,14,14,15,16)[3*$i+$j]];$id=$r.id}
  foreach($k in 0..3){
   $angle=@(90,45,-45,-90)[$k]
   if($i -eq 3 -and $angle -ne -45){continue}
   $x=[int]($src.Width*$k/4);$y=[int]($src.Height*$j/$n)
   $rect=[Drawing.Rectangle]::new($x,$y,([int]($src.Width*($k+1)/4)-$x),([int]($src.Height*($j+1)/$n)-$y))
   $sheet=$i
   if($angle -eq -45){
    $sheet=4
    $slot=@("N0084","N0085","N0086","N0087","N0143","N0188","N0088","N0089").IndexOf($id)
    $x=[int](313.5*($slot%4))
    $rect=[Drawing.Rectangle]::new($x,([int][math]::Floor($slot/4)*627),313,627)
    $alt=[Drawing.Bitmap]::new("$a/sheet4.png")
    $part=$alt.Clone($rect,$alt.PixelFormat)
    $alt.Dispose()
   }else{$part=$src.Clone($rect,$src.PixelFormat)}
   $part.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $part.Dispose()
   [pscustomobject]@{id=$id;frame=$r.frame;angle=$angle;sheet=$sheet;x=$rect.X;y=$rect.Y;width=$rect.Width;height=$rect.Height}
  }
 }
 $src.Dispose()
}
$log|Export-Csv "$a/crops.csv" -NoTypeInformation
