import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.nio.file.*;
import java.util.*;
public class Features {
 static double s,cx,top;
 static BufferedImage b;
 static int red(int x,int y){return b.getRGB(x,y)>>16&255;}
 static double median(java.util.List<Double> a){if(a.isEmpty())return Double.NaN;Collections.sort(a);return (a.get((a.size()-1)/2)+a.get(a.size()/2))/2;}
 static int col;
 static double X(double x){return (x-col-225)/3;}
 static double Y(double y){return (y+190)/3;}
 static double rx(int x){return (x+.5-cx)/s;}
 static double ry(int y){return (y+.5-top)/s;}
 static PrintWriter out;static Graphics2D g;
 static int dx(double x){return (int)Math.round(450+x*6);}
 static int dy(double y){return (int)Math.round(440+(y-65)*6);}
 record Dot(double x,double y,double ink,double fwhm){}
 static void scan(String part,int left,int right,int center,int height,boolean nose,boolean brow){
  var pts=new ArrayList<Dot>();int d=(int)Math.round(s*(brow?1.95:1.65));
  int a0=(int)Math.ceil(cx+s*X(left)-.5),a1=(int)Math.floor(cx+s*X(right)-.5);
  int b0=(int)Math.ceil(top+s*Y(center-height*.5)-.5),b1=(int)Math.floor(top+s*Y(center+height*.5)-.5);
  for(int p=nose?b0:a0;p<=(nose?b1:a1);p++){
   double best=0;Dot hit=null;
   for(int q=nose?a0:b0;q<=(nose?a1:b1);q++){
    int x=nose?q:p,y=nose?p:q;
    int l=red(nose?x-d:x,nose?y:y-d),r=red(nose?x+d:x,nose?y:y+d);
    int bg=Math.min(250,Math.min(l,r));int z=red(x,y);
    if(bg<(brow?121:148)||bg-z<(brow?42:26))continue;
    double peak=bg-z;
    double score=peak*(1-.24*Math.abs(q-(nose?a0+a1:b0+b1)*.5)/Math.max(1,(nose?a1-a0:b1-b0)*.5));
    if(score<=best)continue;
    double mass=0,moment=0,half=0;
    for(int k=1-d;k<d;k++){
     double v=(bg-red(nose?x+k:x,nose?y:y+k))/(double)bg;
     if(v<.055)continue;
     if(v*bg>=peak*.5)half++;
     mass+=v;moment+=k*v;
    }
    if(mass>0){best=score;hit=new Dot(rx(x)+(nose?moment/mass/s:0),ry(y)+(nose?0:moment/mass/s),mass/s,half/s);}
   }
   if(hit!=null)pts.add(hit);
  }
  if(pts.isEmpty())throw new IOExceptionUnchecked(part);
  var ink=new ArrayList<Double>();var half=new ArrayList<Double>();
  double l=1e5,r=-1e5,t=1e5,u=-1e5;
  for(var h:pts){
   ink.add(h.ink);half.add(h.fwhm);
   l=Math.min(l,h.x);r=Math.max(r,h.x);t=Math.min(t,h.y);u=Math.max(u,h.y);
   g.fillOval(dx(h.x)-1,dy(h.y)-1,3,3);
  }
  double width=r-l+(nose?median(half):1/s),heightPx=u-t+(nose?1/s:median(half));
  double vx=(l+r)/2,vy=(u+t)/2;
  g.drawRect(dx(vx-width/2)-2,dy(vy-heightPx/2)-2,(int)Math.round(width*6)+4,(int)Math.round(heightPx*6)+4);
  double span=nose?heightPx:width;
  out.print(","+part);
  for(double v:new double[]{vx,vy,width,heightPx,median(ink),median(half),pts.size()/s,Math.max(0,span-pts.size()/s)})out.printf(",%.3f",v);
  for(int k=0;k<3;k++){
   var list=new ArrayList<Double>();
   for(var h:pts){double f=(nose?h.y-t:h.x-l)/Math.max(.01,span-1/s);if(Math.min(2,(int)(3*f))==k)list.add(h.ink);}
   out.print(list.isEmpty()?",":String.format(",%.3f",median(list)));
  }
  out.println();
 }
 static class IOExceptionUnchecked extends RuntimeException{IOExceptionUnchecked(String x){super(x);}}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);
  var dir=Path.of("../../../artwork/turn-v3");int i=0;
  var marks=Files.readAllLines(Path.of("marks.txt"));
  out=new PrintWriter("measure.csv");
  out.println("id,frame,time,part,x,y,width,height,ink,halfWidth,drawn,gaps,first,middle,last");
  for(String row:Files.readAllLines(dir.resolve("views.csv"))){
   var r=row.split(",");if(!r[6].equals("0")||r[1].equals("96"))continue;
   var file=dir.resolve(r[7]);if(!r[8].equals(HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(file)))))throw new IOException();
   b=ImageIO.read(file.toFile());s=Double.parseDouble(r[11]);cx=Double.parseDouble(r[9]);top=Double.parseDouble(r[10]);
   var m=marks.get(i).split(" ");if(!r[0].equals("N"+m[0]))throw new IOException(r[0]);
   col=i%3*450;i++;
   var panel=new BufferedImage(900,880,1);g=panel.createGraphics();g.setColor(Color.WHITE);g.fillRect(0,0,900,880);
   g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
   for(int j=0;j<2;j++){g.setClip(0,j*440,900,440);var tx=g.getTransform();g.translate(450,440*j);g.scale(6/s,6/s);g.translate(-cx,-top-65*s);g.drawImage(b,0,0,null);g.setTransform(tx);}
   int[] v=Arrays.stream(m).mapToInt(Integer::parseInt).toArray();
   String a=r[0]+","+r[1]+","+r[2];
   out.print(a);g.setColor(new Color(0,179,255));scan("left",v[1],v[2],v[3],12,false,true);
   out.print(a);scan("right",v[4],v[5],v[6],12,false,true);
   out.print(a);g.setColor(new Color(0,153,105));scan("nose",v[7]-11,v[7]+11,v[8],v[9],true,false);
   out.print(a);g.setColor(new Color(207,39,109));scan("mouth",v[10]-25,v[10]+25,v[11],12,false,false);
   g.dispose();ImageIO.write(panel,"png",new File(r[0]+".png"));
  }
  out.close();
 }
}
