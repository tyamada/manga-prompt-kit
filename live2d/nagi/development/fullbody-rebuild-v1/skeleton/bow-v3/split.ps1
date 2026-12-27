Add-Type -AssemblyName System.Drawing
$root=Join-Path $PSScriptRoot '../../artwork/bow-v3'
[void][IO.Directory]::CreateDirectory("$root/art")
$ids=@(Import-Csv "$PSScriptRoot/../bow-v2/frames.csv"|Where-Object views -eq 1).id
$log=foreach($i in 0..7){
 $file=[Drawing.Bitmap]::new("$root/sheet$i.png")
 $n=if($i -eq 7){3}else{4}
 $cuts=@(0)
 for($j=1;$j -lt $n;$j++){
  $target=[int]($file.Height*$j/$n)
  $score=99999
  foreach($y in ($target-55)..($target+55)){
   $cost=[math]::Abs($target-$y)*.01
   for($x=0;$x -lt $file.Width;$x+=2){if($file.GetPixel($x,$y).G -lt 210){$cost++}}
   if($cost -lt $score){$score=$cost;$best=$y}
  }
  if($score -ge 1){throw "No gap $i $j"}
  $cuts+=$best
 }
 $cuts+=$file.Height
 for($j=0;$j -lt $n;$j++){
  $id=$ids[$i*4+$j]
  foreach($k in 0..3){
   $angle=@(90,45,-45,-90)[$k]
   $x=[int]($file.Width*$k/4)
   $rect=[Drawing.Rectangle]::new($x,$cuts[$j],([int]($file.Width*($k+1)/4)-$x),($cuts[$j+1]-$cuts[$j]))
   $part=$file.Clone($rect,$file.PixelFormat)
   $part.Save("$root/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $part.Dispose()
   [pscustomobject]@{id=$id;angle=$angle;sheet=$i;x=$x;y=$rect.Y;width=$rect.Width;height=$rect.Height}
  }
 }
 $file.Dispose()
}
$log|Export-Csv "$root/crops.csv" -NoTypeInformation
