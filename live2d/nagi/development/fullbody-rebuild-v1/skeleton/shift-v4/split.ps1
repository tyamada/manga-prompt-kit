Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/shift-v4"
$ids='N0142','N0187','N0088','N0089','N0187','N0083','N0088','N0089','N0282','N0280'
$xx=275,693,1111,1529,1495,235,1071,1494,1048,1093
$yy=165,165,165,165,159,159,169,169,169,165
$log=foreach($k in 0..9){
 $sheet=@(5,5,5,5,4,4,1,1,6,3)[$k]
 $src=[Drawing.Bitmap]::new("$a/sheet$sheet.png")
 $j=if($k -eq 4){3}elseif($k -eq 5){0}elseif($k -ge 8){2}else{$k%4}
 $angle=if($k -in 4..8){-45}else{45}
  $id=$ids[$k]
  $x=[int](443.5*$j)
  $rect=[Drawing.Rectangle]::new($x,0,443,887)
  $part=$src.Clone($rect,$src.PixelFormat)
  $part.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
  $part.Dispose()
  [pscustomobject]@{id=$id;angle=$angle;sheet=$sheet;x=$x;y=0;width=443;height=887;chinX=$xx[$k];chinY=$yy[$k]}
 $src.Dispose()
}
$log|Export-Csv "$a/crops.csv" -NoTypeInformation
