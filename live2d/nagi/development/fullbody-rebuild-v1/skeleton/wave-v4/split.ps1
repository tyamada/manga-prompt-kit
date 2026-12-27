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
$a="$PSScriptRoot/../../artwork/wave-v4"
$log=foreach($r in (Import-Csv "$PSScriptRoot/marks.csv")){
 $src=[Drawing.Bitmap]::new("$a/sheet$($r.sheet).png")
 $x=if([int]$r.col -eq 0){0}else{[Gutters]::Gap($src,0,0,$src.Width,$src.Height,$true,([double]$r.col/$r.n))}
 $end=if(([int]$r.col+1) -eq [int]$r.n){$src.Width}else{[Gutters]::Gap($src,0,0,$src.Width,$src.Height,$true,(([double]$r.col+1)/$r.n))}
 $rect=[Drawing.Rectangle]::new($x,0,($end-$x),$src.Height)
 $part=$src.Clone($rect,$src.PixelFormat)
 $part.Save("$a/art/$($r.id)-$($r.angle).png",[Drawing.Imaging.ImageFormat]::Png)
 $part.Dispose()
 $r|Select-Object *,@{n='x';e={$x}},@{n='width';e={$rect.Width}},@{n='sheetWidth';e={$src.Width}},@{n='sheetHeight';e={$src.Height}}
 $src.Dispose()
}
$log|Export-Csv "$a/crops.csv" -NoTypeInformation
