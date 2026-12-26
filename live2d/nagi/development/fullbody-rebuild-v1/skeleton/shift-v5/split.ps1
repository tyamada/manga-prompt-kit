Add-Type -AssemblyName System.Drawing
$a="$PSScriptRoot/../../artwork/shift-v5"
$ids='N0082','N0279','N0088','N0089','N0096','N0282','N0097','N0144','N0097','N0144','N0098','N0099'
$xx=257,701,1147,1591,296,704,1111,1517,219,642,1064,1486
$yy=166,166,165,165,157,157,157,157,173,173,173,173
$log=foreach($k in 0..11){
 $sheet=[int][math]::Floor($k/4)
 if($k -lt 2){$sheet=5}
 if($sheet -eq 1){$sheet=6}
 if($k -ge 8){$sheet=3}
 $src=[Drawing.Bitmap]::new("$a/sheet$sheet.png")
 $j=$k%4
 $angle=@(45,90,-45)[[int][math]::Floor($k/4)]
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
