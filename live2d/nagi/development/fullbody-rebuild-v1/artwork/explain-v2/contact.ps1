Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing.Common,System.Drawing.Primitives,System.Console,System.Linq,System.Collections,System.IO.FileSystem,System.Private.Windows.Core,System.Private.Windows.GdiPlus -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Collections.Generic;
using System.Linq;
using System.IO;
public class Gallery{
 public static void Build(string root){
 string[] rows=File.ReadAllLines(root+"/views.csv").Skip(1).ToArray();
 Directory.CreateDirectory(root+"/preview");
 using(var font=new Font("Yu Gothic UI",17,FontStyle.Bold))using(var label=new Font("Yu Gothic UI",14)){
 for(int n=0;n<rows.Length/5;n++){
 string[] info=rows[5*n].Split(',');
 using(Bitmap b=new Bitmap(2250,948))using(Graphics g=Graphics.FromImage(b)){
 g.Clear(Color.FromArgb(237,242,246));g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.PixelOffsetMode=PixelOffsetMode.HighQuality;
 g.FillRectangle(Brushes.MidnightBlue,0,0,2250,54);
 g.DrawString("瀬尾 凪     ／     説明     "+double.Parse(info[2]).ToString("F3")+" 秒     F"+info[1]+"     "+info[0],font,Brushes.White,24,9);
 g.DrawString("本人基準     ｜     通し "+double.Parse(info[4]).ToString("F3")+" 秒",label,Brushes.White,1920,11);
 for(int j=0;j<5;j++){
 string[] v=rows[n*5+j].Split(',');
 double cx=double.Parse(v[9]),top=double.Parse(v[10]),s=.86/double.Parse(v[11]);
 int x=450*j;
 g.FillRectangle(Brushes.White,x+2,58,446,890);
 g.DrawString(new string[]{"右側 90°","右前 45°","正面原画","左前 45°","左側 90°"}[j],font,Brushes.DarkSlateGray,x+176,62);
 var st=g.Save();g.SetClip(new Rectangle(x+2,100,446,837));
 using(Bitmap a=new Bitmap(root+"/"+v[7])){
 g.DrawImage(a,(float)(x+225+(j==2?8:0)-cx*s),(float)(118-top*s),(float)(a.Width*s),(float)(a.Height*s));}
 g.Restore(st);
 g.DrawLine(Pens.SlateGray,x+33,919,x+415,919);
 }
 b.Save(root+"/preview/F"+int.Parse(info[1]).ToString("D3")+"-"+info[0]+".jpg",ImageFormat.Jpeg);
 }
 }
 }}
}
'@
[Gallery]::Build($PSScriptRoot)
