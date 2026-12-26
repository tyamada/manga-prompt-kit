Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing.Common,System.Drawing.Primitives,System.Console,System.Linq,System.Collections,System.IO.FileSystem,System.Private.Windows.Core,System.Private.Windows.GdiPlus -TypeDefinition @'
using System;
using System.Drawing;
public static class Gutters {
 public static int Gap(Bitmap b,int x0,int y0,int w,int h,bool vertical,double frac){
  int size=vertical?w:h; double best=1e9;
  int at=(int)Math.Round(size*frac),start=-1;
  for(int i=0;i<=size;i++){
   bool empty=i<size;
   for(int j=0;empty&&j<(vertical?h:w);j++){
    Color c=b.GetPixel(x0+(vertical?i:j),y0+(vertical?j:i));
    if(c.G<208&&c.A>100)empty=false;
   }
   if(empty&&start<0)start=i;
   if(!empty&&start>=0){
    int mid=(start+i)/2;
    double score=Math.Abs(mid-size*frac)-Math.Min(18,i-start)*.35;
    if(start>0&&i<size&&i-start>=2&&score<best&&Math.Abs(mid-size*frac)<size*.115){best=score;at=mid;}
    start=-1;
   }
  }
  if(best>1e6)Console.WriteLine("CHECK cut "+frac+" at "+at);
  return at;
 }
}
'@
$a="$PSScriptRoot/../../artwork/wave-v3"
$rows=@(Import-Csv "$a/../wave-v1/front.csv"|Where-Object id -notin N0278,N0283,N0284,N0285,N0286)
$log=foreach($i in 0..18){
 if(!(Test-Path "$a/sheet$i.png")){continue}
 $src=[Drawing.Bitmap]::new("$a/sheet$i.png")
 [Console]::WriteLine("sheet $i")
 $mid=[Gutters]::Gap($src,0,0,$src.Width,$src.Height,$false,.5)
 foreach($j in 0..1){
  $r=$rows[2*$i+$j];$id=$r.id
  $y=if($j){$mid}else{0}
  $h=if($j){$src.Height-$mid}else{$mid}
  $cuts=@(0)
  foreach($k in 1..3){$cuts+=[Gutters]::Gap($src,0,$y,$src.Width,$h,$true,($k/4))}
  $cuts+=$src.Width
  foreach($k in 0..3){
   if(($i -in 1,3) -and $k -eq 3){continue}
   $angle=@(90,45,-45,-90)[$k]
   if($angle -eq 45 -and $id -in 'N0241','N0253','N0264','N0265','N0243','N0266'){continue}
   if($angle -eq 90 -and $id -in 'N0245','N0193','N0258','N0246','N0259','N0238','N0260','N0247','N0250','N0240'){continue}
   if($angle -eq -45 -and $id -in 'N0245','N0193','N0258','N0259','N0260','N0247','N0149','N0194','N0243','N0266'){continue}
   if($angle -eq -90 -and $id -in 'N0258','N0246','N0250','N0240'){continue}
   $x=$cuts[$k];$w=$cuts[$k+1]-$x
   $rect=[Drawing.Rectangle]::new($x,$y,$w,$h)
   $part=$src.Clone($rect,$src.PixelFormat)
   $part.Save("$a/art/$id-$angle.png",[Drawing.Imaging.ImageFormat]::Png)
   $part.Dispose()
   [pscustomobject]@{id=$id;frame=$r.frame;angle=$angle;sheet=$i;sheetWidth=$src.Width;sheetHeight=$src.Height;x=$x;y=$y;width=$w;height=$h}
  }
 }
 $src.Dispose()
}
$log|Export-Csv "$a/crops.csv" -NoTypeInformation
