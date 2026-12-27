import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.nio.file.*;
import java.util.*;
public class Eye {
 static double s,cx,top;
 static BufferedImage b;
 static double val(int x,int y){
  int c=b.getRGB(x,y);return Math.max(c&255,Math.max(c>>16&255,c>>8&255));
 }
 static double mid(ArrayList<Double> a){Collections.sort(a);return a.isEmpty()?Double.NaN:a.get(a.size()/2);}
 static double[] line(double x,double y,boolean upper){
  var yy=new ArrayList<Double>();var widths=new ArrayList<Double>();
  int X=(int)(cx+s*x),radius=(int)(s*.70);
  for(int u=X-radius;u<=X+radius;u++){
   double best=0,at=0,w=0;
   for(int v=(int)(top+(y-2.6)*s);v<=top+(y+2.6)*s;v++){
    double py=(v+.5-top)/s;
    if(upper){
     if(val(u,v)>45)continue;
     int start=v;
     while(val(u,v+1)<=45 && v<top+(y+3.2)*s)v++;
     double center=((start+v+1)*.5-top)/s,th=(v-start+1)/s;
     double score=Math.min(th,2.3)-.63*Math.abs(center-y);
     if(score>best){best=score;at=center;w=th;}
    }else{
     if(Math.abs(py-y)>1.05)continue;
     double light=val(u,v);
     double score=(225-light)*Math.exp(-.95*Math.pow(py-y,2));
     if(score>best&&light<=val(u,v-1)&&light<=val(u,v+1)){
      best=score;at=py;w=0;
      for(int k=-(int)Math.ceil(.5*s);k<=Math.ceil(.5*s);k++){
       double cover=Math.min(1,Math.max(0,.5*s+.5-Math.abs(k)));
       w+=cover*Math.max(0,(225-val(u,v+k))/225)/s;
      }
     }
    }
   }
   if(best>0&&(!upper||w<4.1)){yy.add(at);widths.add(w);}
  }
  return new double[]{mid(yy),mid(widths)};
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);
  var dir=Path.of("../../../artwork/turn-v3");var lines=Files.readAllLines(Path.of("marks.txt"));
  var out=new PrintWriter("measure.csv");
  out.println("id,frame,seconds,side,pxPerUnit,pupilX,pupilY,upperStart,upperEnd,upperSpan,lowerStart,lowerEnd,lowerSpan,upperY,lowerY,lineGap,upperOuter,upperMiddle,upperInner,lowerInk,outerX,innerX,upperOuterY,upperInnerY,lowerOuterInk,lowerInnerInk,lowerOuterX,lowerInnerX");
  int i=0;
  for(String row:Files.readAllLines(dir.resolve("views.csv"))){
   var r=row.split(",");if(!r[6].equals("0")||r[1].equals("96"))continue;
   var file=dir.resolve(r[7]);if(!r[8].equals(HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(file)))))throw new IOException();
   b=ImageIO.read(file.toFile());s=Double.parseDouble(r[11]);cx=Double.parseDouble(r[9]);top=Double.parseDouble(r[10]);
   var m=lines.get(i++).split(" ");if(!r[0].equals("N"+m[0]))throw new IOException(r[0]);
   var view=new BufferedImage(960,320,1);var g=view.createGraphics();
   g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
   g.setColor(Color.WHITE);g.fillRect(0,0,960,320);g.setStroke(new BasicStroke(1.6f));
   for(int dy:new int[]{0,160}){
    g.setClip(0,dy,960,160);var old=g.getTransform();
    g.translate(480,dy+80);g.scale(6/s,6/s);g.translate(-cx,-top-95*s);g.drawImage(b,0,0,null);g.setTransform(old);
   }
   for(int j=0;j<2;j++){
    double[] d=new double[8];for(int k=0;k<8;k++)d[k]=(Integer.parseInt(m[1+j*8+k])-(k<5?300:45))/3.+(k<5?0:95);
    double sum=0,mx=0,my=0;
    for(int ix=(int)(cx+(d[4]-1.8)*s);ix<=cx+(d[4]+1.8)*s;ix++)
     for(int iy=(int)(top+(d[5]-1.85)*s);iy<=top+(d[5]+1.85)*s;iy++){
      double px=(ix+.5-cx)/s,py=(iy+.5-top)/s;
      if(py<d[6]+2||Math.abs(py-d[5])>1.85||Math.abs(px-d[4])>1.8)continue;
      double w=Math.max(0,56-val(ix,iy));
      sum+=w;mx+=w*px;my+=w*py;
     }
    if(sum>0){d[4]=mx/sum;d[5]=my/sum;}
    double x=d[4];var a=line(x,d[6],true);var l=line(x,d[7],false);
    double outer=x+.59*(d[j]-x),inner=x+.64*(d[1-j]-x);
    var o=line(outer,d[6]+.65,true);var h=line(inner,d[6]+.76,true);
    double outX=x+.61*(d[2+j]-x),inX=x+.61*(d[3-j]-x);
    var lo=line(outX,d[7]-.4,false);var li=line(inX,d[7]-.4,false);
    out.printf("%s,%s,%s,%s,%.5f",r[0],r[1],r[2],j==0?"left":"right",s);
    for(double z:new double[]{x,d[5],d[0],d[1],d[1]-d[0],d[2],d[3],d[3]-d[2],a[0],l[0],l[0]-a[0],o[1],a[1],h[1],l[1],outer,inner,o[0],h[0],lo[1],li[1],outX,inX})out.print(Double.isNaN(z)?",":String.format(",%.3f",z));
    out.println();
    for(int k=0;k<2;k++){
     g.setColor(k==0?new Color(0,200,255):new Color(255,115,35));
     int left=(int)(480+6*d[k*2]),right=(int)(480+6*d[k*2+1]),y=(int)(240+6*((k==0?a:l)[0]-95));
     g.drawLine(left,y,right,y);for(int u:new int[]{left,right})g.drawLine(u,y-5,u,y+5);
    }
    g.setColor(Color.YELLOW);g.drawOval((int)(480+6*x)-5,(int)(240+6*(d[5]-95))-5,10,10);
    g.setColor(Color.GREEN);for(double u:new double[]{outer,x,inner})g.drawLine((int)(480+6*u),(int)(240+6*(d[6]-95))-16,(int)(480+6*u),(int)(240+6*(d[6]-95))-8);
   }
   g.dispose();ImageIO.write(view,"png",new File(r[0]+".png"));
  }
  out.close();
 }
}
