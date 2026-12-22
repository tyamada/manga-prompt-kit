Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing.Common,System.Drawing.Primitives,System.Console,System.Linq,System.Collections,System.IO.FileSystem,System.Private.Windows.Core,System.Private.Windows.GdiPlus -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using static System.Math;
using P=System.Drawing.PointF;
public class Paint{
class V{
public double x,y,z;
public V(double a,double b,double c){x=a;y=b;z=c;}
}
static Dictionary<string,V> pts=new Dictionary<string,V>();
static Graphics g;
static double sin,cos;
static float zoom=2;
static P pt(string k){V v=pts[k];return new P((float)(320-v.x*cos+v.z*sin),(float)(40+v.y));}
static double depth(string k){V v=pts[k];return v.x*sin+v.z*cos;}
static Color c(string h){int k=Convert.ToInt32(h,16);return Color.FromArgb(255,(k>>16)&255,(k>>8)&255,k&255);}
static Pen pen(string h,float w){return new Pen(c(h),w){StartCap=LineCap.Round,EndCap=LineCap.Round,LineJoin=LineJoin.Round};}
static P p(double x,double y){return new P((float)x,(float)y);}
static void poly(string h,params P[] a){using(var b=new SolidBrush(c(h)))g.FillPolygon(b,a);}
static void curve(string h,float w,params P[] a){using(var n=pen(h,w))g.DrawCurve(n,a,.48f);}
static void line(string h,float w,params P[] a){using(var n=pen(h,w))g.DrawLines(n,a);}
static void path(GraphicsPath a,string h,string o,float w){
 using(var b=new SolidBrush(c(h)))g.FillPath(b,a);
 if(o!="")using(var n=pen(o,w))g.DrawPath(n,a);}
static double len(P a,P b){return Sqrt(Pow(a.X-b.X,2)+Pow(a.Y-b.Y,2));}
static void local(P a,P b){g.TranslateTransform(a.X,a.Y);g.RotateTransform((float)(Atan2(b.Y-a.Y,b.X-a.X)*180/PI-90));}
static void sleeve(bool lower){
 P a=pt(lower?"elbow":"shoulder"),b=pt(lower?"wrist":"elbow");
 double l=len(a,b),d=Abs(depth(lower?"wrist":"elbow")-depth(lower?"elbow":"shoulder"))/(lower?133:123);
 var state=g.Save();local(a,b);
 double L=Max(8,l-(lower?16*(1-d*.6):0)),w=lower?22:21;
 string ink="504957";
 using(var outline=new GraphicsPath()){
 if(!lower){
 outline.AddBezier(p(-19,5),p(-16,-28),p(15,-28),p(20,0));
 outline.AddBezier(p(20,0),p(23,L*.23),p(18,L*.55),p(23,L*.8));
 outline.AddBezier(p(23,L*.8),p(30,L+22),p(-23,L+28),p(-22,L));
 outline.AddBezier(p(-22,L),p(-25,L*.8),p(-18,L*.45),p(-19,5));
 }else{
 outline.AddBezier(p(-21,-2),p(-17,-21),p(15,-23),p(22,0));
 outline.AddBezier(p(22,0),p(23,L*.39),p(18,L*.62),p(21,L*.81));
 outline.AddBezier(p(21,L*.81),p(22,L*.96),p(17,L+4),p(12,L+5));
 outline.AddBezier(p(12,L+5),p(4,L+10),p(-18,L+7),p(-20,L-3));
 outline.AddBezier(p(-20,L-3),p(-24,L*.7),p(-19,L*.52),p(-21,-2));}
 outline.CloseFigure();
 using(var br=new LinearGradientBrush(p(-26,0),p(27,0),c("ad9fb9"),c("f8f3fc"))){
 br.InterpolationColors=new ColorBlend{Colors=new[]{c("afa2bf"),c("d1c6de"),c("ede7f3"),c("e3daed"),c("b8acc9")},Positions=new[]{0f,.18f,.54f,.8f,1f}};
 g.FillPath(br,outline);}
 using(var n=pen(ink,1.18f)){
 if(lower){var st=g.Save();g.SetClip(new RectangleF(-36,6,72,175));g.DrawPath(n,outline);g.Restore(st);}
 else g.DrawPath(n,outline);}
 g.SetClip(outline);
 if(lower){
 using(var br=new SolidBrush(c("ded5e9")))g.FillEllipse(br,-16,-16,32,22);
 }
 if(!lower){
 poly("c0b4cf",p(-22,14),p(-10,L*.63),p(2,L*.28),p(-6,L*.71),p(-18,L*.84),p(-22,L*.96));
 poly("b3a5c2",p(26,L*.25),p(10,L*.82),p(-15,L*.94),p(24,L));
 curve("988ba8",.8f,p(-18,L*.72),p(-9,L*.64),p(2,L*.36));
 curve("9c90ad",.85f,p(10,L*.8),p(17,L*.51),p(17,L*.33));
 curve("fff9ff",1.35f,p(-11,-12),p(1,-17),p(13,-11));
 }else{
 poly("b6a8c6",p(-26,4),p(-6,L*.24),p(13,L*.12),p(-13,L*.36),p(-22,L*.71));
 poly("c7bbd4",p(24,L*.21),p(1,L*.75),p(-14,L*.85),p(15,L*.78),p(22,L*.68));
 poly("afa1be",p(-22,L*.7),p(-10,L*.92),p(4,L*.87),p(20,L*.87),p(23,L+8),p(-21,L+5));
 curve("a595b3",.85f,p(-16,5),p(-6,1),p(6,3),p(14,8));curve("8d819f",.95f,p(-19,L*.27),p(-4,L*.19),p(11,L*.14));
 curve("fff8ff",.86f,p(-15,L*.25+2),p(0,L*.19+1),p(12,L*.14+1));
 curve("a194b0",.8f,p(18,L*.42),p(11,L*.63),p(-7,L*.8));
 curve("9689a6",.85f,p(-15,L*.86),p(-3,L*.91),p(14,L*.86));}
 }
 g.Restore(state);
}
static void cuff(){
 var st=g.Save();P b=pt("wrist");local(pt("elbow"),b);g.TranslateTransform(0,(float)len(pt("elbow"),b));
 double d=Abs(depth("wrist")-depth("elbow"))/133;
 double l=18*(1-.72*d),h=3+10*d;
 using(var a=new GraphicsPath()){
 a.AddBezier(p(-15,-l),p(-10,-l-h),p(10,-l-h),p(15,-l));a.AddLine(p(15,-l),p(14,0));
 a.AddBezier(p(14,0),p(8,h),p(-8,h),p(-14,0));a.CloseFigure();path(a,"e5deef","51485c",1.1f);
 poly("c2b6cf",p(-14,-l),p(-6,-l-1),p(-7,2),p(-13,0));}
 using(var a=new GraphicsPath()){a.AddEllipse(-14,(float)-h,28,(float)(h*2));path(a,"9b8da7","61556e",.9f);}
 using(var a=new GraphicsPath()){a.AddEllipse(-11,(float)-l-1,4,4);path(a,"f8f3f9","766887",.75f);}
 g.Restore(st);}
static void hand(){
 string ink="754939",skin="ffdecd",shade="e8af98";
 string[] names={"index","middle","ring","little","thumb"};
 var fingers=names.OrderBy(k=>depth(k+"Tip")).ToArray();
 var palm=pt("palm");var wrist=pt("wrist");
 var kn=names.Take(4).Select(k=>pt(k+"MCP")).ToArray();
 var web=pt("thumbIP");var tip=pt("indexMCP");
 var saddle=p(web.X*.25+tip.X*.47+palm.X*.28,web.Y*.25+tip.Y*.47+palm.Y*.28);
 double off=Max(0,Min(1,(pts["wrist"].z+10)/95));
 for(int pass=0;pass<2;pass++){
  foreach(P a in kn)line(pass==0?ink:skin,pass==0?13.2f:11,palm,a);
  line(pass==0?ink:skin,pass==0?24:21.8f,wrist,palm);
  line(pass==0?ink:skin,pass==0?14:12,kn);
  foreach(string k in fingers){
   bool t=k=="thumb";P[] pts2=t?new[]{palm,pt(k+"CMC"),pt(k+"MCP"),pt(k+"IP"),pt(k+"Tip")}:new[]{pt(k+"MCP"),pt(k+"PIP"),pt(k+"DIP"),pt(k+"Tip")};
   float w=t?10.4f:k=="little"?7.3f:8.6f;
   if(pass==0)curve(ink,w+2.1f,pts2);
   else{
    curve("946653",w+1.45f,pts2);
    curve(shade,w,pts2);
    curve(skin,w-1.2f,pts2.Select(q=>p(q.X+.38,q.Y-.62)).ToArray());
    P end=pts2.Last(),joint=pts2[pts2.Length-2];
    if(len(end,joint)>4)line("fff0df",1.2f,end,p((end.X+joint.X)/2,(end.Y+joint.Y)/2));
   }
  }
 }
 for(int j=0;j<4;j++)line(skin,10,palm,kn[j]);
 line(skin,10,kn);line("efbda5",20,wrist,palm);line(skin,18.5f,p(wrist.X+1,wrist.Y-.2),p(palm.X+.6,palm.Y-.4));
 poly(skin,palm,kn[3],kn[1],kn[0],saddle,web,pt("thumbMCP"));
 line(skin,10,palm,kn[3]);
 if(len(tip,web)>14&&len(wrist,palm)>13){
 var a0=p(web.X*.64+tip.X*.36,web.Y*.64+tip.Y*.36);
 poly(skin,palm,pt("thumbMCP"),web,a0,tip);
 if(len(tip,web)>21){var m=p(web.X*.43+tip.X*.57,web.Y*.43+tip.Y*.57);var n=p(m.X*.76+palm.X*.24,m.Y*.76+palm.Y*.24);
 poly(skin,web,tip,n);
 curve("a97460",.78f,p(web.X*.78+tip.X*.22,web.Y*.78+tip.Y*.22),m,p(web.X*.26+tip.X*.74,web.Y*.26+tip.Y*.74));}
 }
 line(skin,11.5f,palm,pt("thumbCMC"),pt("thumbMCP"));
 if(off>.5&&len(palm,wrist)>14){
 var st=g.Save();local(wrist,palm);
 curve("dda18d",.82f,p(-4,15),p(1,19),p(4,23));
 g.Restore(st);}
}
static int[] center={230,705,1150,1618};
static int[] top={43,46,43,41},bottom={813,815,815,810};
static void face(int j,int index,int open){
 var st=g.Save();
 float x=new float[]{258,727,1136,1575}[j],y=new float[]{149,152,151,150}[j];
 if(open>=1){
 double a=j==0||j==3?3.1:5.6,h=open*.92;
 using(var s=new GraphicsPath()){
 s.AddBezier(p(x-a,y-1),p(x-a*.3,y-2),p(x+a*.4,y-2),p(x+a,y-1));
 s.AddBezier(p(x+a,y-1),p(x+a*.5,y+h),p(x-a*.5,y+h),p(x-a,y-1));
 path(s,"924e51","6f4343",.7f);}
 if(open>2)curve("f69990",1.1f,p(x-a*.4,y+h*.33),p(x,y+h*.4),p(x+a*.4,y+h*.33));}
 if(index==30&&j<3){
 double px=new double[]{249,706,1123,0}[j],py=new double[]{121,123,123,0}[j];
 double w=j==2?6:9;
 using(var q=new GraphicsPath()){
 q.AddEllipse((float)(px-w-1),(float)py-7,(float)(2*w+2),16);path(q,"ffddcd","",0);}
 curve("393143",2,p(px-w,py+2),p(px,py),p(px+w,py+1));}
 g.Restore(st);}
static void draw(Bitmap src,int j,int index,int open,string file){
 double a=new double[]{90,45,-45,-90}[j]*PI/180;sin=Sin(a);cos=Cos(a);
 using(Bitmap b=new Bitmap(1280,2020,PixelFormat.Format32bppArgb)){
 using(g=Graphics.FromImage(b)){
 g.SmoothingMode=SmoothingMode.AntiAlias;g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.PixelOffsetMode=PixelOffsetMode.HighQuality;
 g.ScaleTransform(zoom,zoom);
 if(j>=2){sleeve(false);sleeve(true);cuff();hand();}
 var st=g.Save();
 float sc=930f/(bottom[j]-top[j]);
 g.TranslateTransform(320-sc*center[j],40-sc*top[j]);g.ScaleTransform(sc,sc);
 g.SetClip(new Rectangle(j*464,0,464,847));g.DrawImage(src,0,0,1857,847);
 face(j,index,open);
 g.Restore(st);
 if(j<2){sleeve(false);sleeve(true);cuff();hand();}
 }
 using(Bitmap outp=new Bitmap(960,1515)){
 using(Graphics gr=Graphics.FromImage(outp)){
 gr.InterpolationMode=InterpolationMode.HighQualityBicubic;gr.PixelOffsetMode=PixelOffsetMode.HighQuality;
 gr.DrawImage(b,0,0,960,1515);}
 outp.Save(file,ImageFormat.Png);}
 }}
public static void Run(string root,string which){
 var tab=File.ReadAllLines(root+"/arm.csv").Skip(1).Select(x=>x.Split(',')).ToArray();
 using(Bitmap orig=new Bitmap(root+"/plate.png"))using(Bitmap src=new Bitmap(orig.Width,orig.Height,PixelFormat.Format32bppArgb)){
 using(var gg=Graphics.FromImage(src))gg.DrawImageUnscaled(orig,0,0);
 for(int y=0;y<src.Height;y++)for(int x=0;x<src.Width;x++){
 Color z=src.GetPixel(x,y);int w=Min(z.R,Min(z.G,z.B));
 if(w>239)src.SetPixel(x,y,Color.FromArgb(Max(0,(250-w)*23),z));}
 int index=-1;
 foreach(var row in File.ReadAllLines(root+"/observations.csv").Skip(1)){
 index++;var q=row.Split(',');string id=q[0];
 if(id=="N0275"||id=="N0278"||!(which=="all"||which.Split(',').Contains(index.ToString())))continue;
 pts.Clear();foreach(var r in tab.Where(v=>v[0]==id))pts[r[2]]=new V(double.Parse(r[3]),double.Parse(r[4]),double.Parse(r[5]));
 string[] angles={"right90","right45","left45","left90"};
 for(int j=0;j<4;j++)draw(src,j,index,int.Parse(q[8]),root+"/art/"+id+"-"+angles[j]+".png");
 }
 }}
}

'@
[Paint]::Run($PSScriptRoot,'all')
