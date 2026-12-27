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
 var lines=File.ReadAllLines(root+"/lines.csv").Skip(1).Select(x=>x.Split(',')).ToLookup(x=>x[0]+"-"+x[1]);
 root+="/../../artwork/wave-v5";
 string[] rows=File.ReadAllLines(root+"/views.csv").Skip(1).ToArray();
 Directory.CreateDirectory(root+"/../../skeleton/wave-v5/preview");
 using(var font=new Font("Yu Gothic UI",17,FontStyle.Bold))using(var label=new Font("Yu Gothic UI",14)){
 for(int n=0;n<rows.Length/5;n++){
 string[] info=rows[5*n].Split(',');
 using(Bitmap b=new Bitmap(2250,948))using(Graphics g=Graphics.FromImage(b)){
 g.Clear(Color.FromArgb(237,242,246));g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.PixelOffsetMode=PixelOffsetMode.HighQuality;
 g.FillRectangle(Brushes.MidnightBlue,0,0,2250,54);
 g.DrawString("瀬尾 凪     ／     あいさつ     "+double.Parse(info[2]).ToString("F3")+" 秒     F"+info[1]+"     "+info[0],font,Brushes.White,24,9);
 g.DrawString("本人基準     ｜     通し "+double.Parse(info[4]).ToString("F3")+" 秒",label,Brushes.White,1920,11);
 g.DrawString("青   体      緑   指・接地      紫   顔・補助点      朱   10px超",label,Brushes.White,900,11);
 for(int j=0;j<5;j++){
 string[] v=rows[n*5+j].Split(',');
 double cx=double.Parse(v[9]),top=double.Parse(v[10]),s=.86/double.Parse(v[11]);
 int x=450*j;
 g.FillRectangle(Brushes.White,x+2,58,446,890);
 g.DrawString(new string[]{"右側 90°","右前 45°","正面原画","左前 45°","左側 90°"}[j],font,Brushes.DarkSlateGray,x+176,62);
 if(v[7]=="")g.DrawString("推定",label,Brushes.SlateGray,x+20,65);
 var st=g.Save();g.SetClip(new Rectangle(x+2,100,446,837));
 if(v[7]!="")using(Bitmap a=new Bitmap(root+"/"+v[7])){
 g.DrawImage(a,(float)(x+225+(j==2?63:j==3?36:0)-cx*s),(float)(118-top*s),(float)(a.Width*s),(float)(a.Height*s));}
 g.SmoothingMode=SmoothingMode.AntiAlias;
 using(var wash=new SolidBrush(Color.FromArgb(62,255,255,255)))g.FillRectangle(wash,x+2,100,446,837);
 foreach(var r in lines[n+"-"+v[6]]){
 float tx=x+225+(j==2?63:j==3?36:0),ty=118;
 float u=tx+.86f*float.Parse(r[2]),w=ty+.86f*float.Parse(r[3]),px=tx+.86f*float.Parse(r[4]),py=ty+.86f*float.Parse(r[5]);
 bool main=r[6]=="body",finger=r[6]=="finger";
 Color c=main?Color.FromArgb(0,79,147):finger?Color.FromArgb(0,124,110):r[6]=="contact"?Color.Green:Color.FromArgb(132,64,157);
 float rad=main?4.2f:finger?1.9f:2.1f;
 using(var under=new Pen(Color.FromArgb(217,255,255,255),main?4.6f:2.3f))g.DrawLine(under,u,w,px,py);
 using(var pen=new Pen(c,main?2.5f:1.2f))g.DrawLine(pen,u,w,px,py);
 using(var dot=new SolidBrush(r[7]=="1"?Color.OrangeRed:c))g.FillEllipse(dot,u-rad,w-rad,2*rad,2*rad);
 g.DrawEllipse(Pens.White,u-rad,w-rad,2*rad,2*rad);
 }
 g.Restore(st);
 g.DrawLine(Pens.SlateGray,x+33,919,x+415,919);
 }
 b.Save(root+"/../../skeleton/wave-v5/preview/F"+int.Parse(info[1]).ToString("D3")+"-"+info[0]+".jpg",ImageFormat.Jpeg);
 }
 }
 }}
}
'@
[Gallery]::Build($PSScriptRoot)
