package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Fit78 extends Reference {
 static class P { double x,y,dx,dy,sx=1,sy=1;P(double a,double b){x=a;y=b;} }
 static Map<String,P[]> data=new TreeMap<>();
 static int[] a,b;
 static int[] pixels(String path)throws Exception{
  var img=page(W,H);var g=img.createGraphics();g.drawImage(ImageIO.read(new File(path)),0,0,null);g.dispose();
  return img.getRGB(0,0,W,H,null,0,W);
 }
 static int mode(int t){return t>=15&&t<=96?1:t>=105&&t<=189?2:t>=198&&t<=278?3:t>=287&&t<=389?4:t>=504&&t<=566?6:0;}
 static void fit(P p,int w,int h,int range,boolean lips){
  int x=(int)round(p.x),y=(int)round(p.y);
  double best=1e9;
  for(double sy:lips?new double[]{1,.85,1.16,1.32,1.52,1.72}:new double[]{1})
  for(int dy=-range;dy<=range;dy++)for(int dx=-range;dx<=range;dx++){
   double err=0;int n=0;
   for(int j=-h;j<=h;j+=lips?1:2){
    int yy=y+(int)round((j-dy)/sy);
    for(int i=-w;i<=w;i+=lips?1:2){
     int xx=x+i;if(xx<0||xx>=512||xx-dx<0||xx-dx>=512)continue;
     err+=min(450,diff(a[(y+j)*512+xx],b[yy*512+xx-dx]));n++;
    }
   }
   err=err/n+.17*(dx*dx+dy*dy)+2*abs(1-sy);
   if(err<best){best=err;p.dx=dx;p.dy=dy;p.sy=sy;}
  }
 }
 public static void main(String[]args)throws Exception{
  var root=Path.of(args[0]);var ref=Files.readAllLines(root.resolve("reference-ids.csv"));
  for(String line:Files.readAllLines(root.resolve("anchors-r1.csv")).subList(1,Files.readAllLines(root.resolve("anchors-r1.csv")).size())){
   var r=line.split(",");int t=Integer.parseInt(r[0]);int n=mode(t);String id=r[4];
   if(n==0)continue;
   boolean face=id.matches("eye.[RL]|mouth");
   if(face?n!=3&&n!=6:n==6||!id.matches("(elbow|wrist|palm|middleTip)\\.[RL]")||n<=2&&id.endsWith("L"))continue;
   data.computeIfAbsent(id,q->new P[567])[t]=new P(256+Double.parseDouble(r[9]),45.5+Double.parseDouble(r[10]));
  }
  for(int t=0;t<567;t++){
   int n=mode(t);if(n==0)continue;
   a=pixels(ref.get(t+1).split(",")[5]+".png");b=pixels("before"+t+".png");
   for(var e:data.entrySet()){
    String id=e.getKey();var p=e.getValue()[t];if(p==null)continue;
    if(id.equals("mouth"))fit(p,14,11,5,true);
    else if(id.startsWith("eye"))fit(p,15,8,n==3?7:4,false);
    else if(id.startsWith("elbow"))fit(p,31,32,9,false);
    else if(id.startsWith("middle"))fit(p,20,21,10,false);
    else fit(p,22,23,10,false);
   }
  }
  try(var log=new PrintWriter(root.resolve("fit.csv").toFile())){
   log.println("frame,control,x,y,dx,dy,scaleY");
   for(var e:data.entrySet())for(int t=0;t<567;t++){
    P p=e.getValue()[t];if(p==null)continue;
    double x=0,y=0,s=0,sum=0;
    for(int j=-5;j<=5;j++){if(t+j>=567||mode(t+j)!=mode(t))continue;P q=e.getValue()[t+j];if(q==null)continue;
     double w=exp(-j*j/6.);x+=w*q.dx;y+=w*q.dy;s+=w*(q.sy-1);sum+=w;}
    int edge=0;while(edge<6&&t+edge<567&&mode(t-edge)==mode(t)&&mode(t+edge)==mode(t))edge++;
    double gain=.80*(.5-.5*cos(PI*(edge-1)/5))/sum;
    log.printf(Locale.ROOT,"%d,%s,%.4f,%.4f,%.4f,%.4f,%.4f%n",t,e.getKey(),p.x,p.y,x*gain,y*gain,1+s*gain);
   }
  }
 }
}
