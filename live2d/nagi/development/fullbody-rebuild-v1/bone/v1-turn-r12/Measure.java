package fresh;
import com.live2d.sdk.cubism.core.*;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.nio.file.*;
import java.util.*;
public class Measure extends Track {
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

 record Mark(CubismDrawableView d, Pixel px){
  double x(){return Track.x((float)px.at(d.getVertexPositions(),0));}
  double y(){return Track.y((float)px.at(d.getVertexPositions(),1));}
 }
 static Mark mark(CubismDrawableView d,double xx,double yy){
  var p=d.getVertexPositions();var ix=d.getIndices();Pixel best=null;double min=1e8;
  for(int h=0;h<ix.length;h+=3){
   int a=ix[h]*2,b=ix[h+1]*2,c=ix[h+2]*2;
   double X=x(p[a]),Y=y(p[a+1]),q=xx-X,r=yy-Y;
   double bx=x(p[b])-X,by=y(p[b+1])-Y,cxx=x(p[c])-X,cy=y(p[c+1])-Y,det=bx*cy-by*cxx;
   if(Math.abs(det)<1e-6)continue;
   double u=(q*cy-r*cxx)/det,v=(bx*r-by*q)/det;
   double err=Math.max(0,-u)+Math.max(0,-v)+Math.max(0,u+v-1);
   if(err<min){min=err;best=new Pixel(a,b,c,u,v);}
  }
  return new Mark(d,best);
 }
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);Locale.setDefault(Locale.ROOT);
  var marks=Files.readAllLines(dir.resolve("../v1-turn-r9/eye-art/measure.csv"));
  Files.createDirectories(dir.resolve("eye/frames"));
  s=3*3718./3720;cx=240;top=3*(975-930*3718./3720)-357;
  try(var out=new PrintWriter(dir.resolve("eye/measured.csv").toFile())){
   out.println("rev,frame,side,pupilX,pupilY,upperStart,upperEnd,upperSpan,lowerStart,lowerEnd,lowerSpan,upperY,lowerY,lineGap,upperOuter,upperMiddle,upperInner,lowerInk,lowerOuterInk,lowerInnerInk,rasterUpperY,rasterLowerY,centralScale,lowerScale,outerProjected,midProjected,innerProjected,lowerProjected");
   for(int rev=11;rev<=12;rev++){
    var model=CubismMoc.instantiate(Files.readAllBytes(dir.resolve((rev==11?"../v1-turn-r11/":"")+"viewer/Nagi.moc3"))).instantiateModel();
    var param=model.findParameterView("ParamBoneFrame");
    for(int side=0;side<2;side++){
     param.setValue(398);model.update();
     var r=marks.get(side+1).split(",");var suffix=side==0?"_R":"_L";
     var iris=model.findDrawableView("Iris"+suffix);var up=model.findDrawableView("LashUpper"+suffix);var low=model.findDrawableView("LashLower"+suffix);
     double X=Double.parseDouble(r[5]),Y=Double.parseDouble(r[6]);
     var pupil=mark(iris,X,Y);var A=mark(up,Double.parseDouble(r[7]),94);var B=mark(up,Double.parseDouble(r[8]),94);
     var C=mark(low,Double.parseDouble(r[10]),102);var D=mark(low,Double.parseDouble(r[11]),102);
     var U=mark(up,X,93.5);var L=mark(low,X,104.5);
     var U1=mark(up,X,92);var U2=mark(up,X,95);var L1=mark(low,X,104);var L2=mark(low,X,105);
     double xo=Double.parseDouble(r[20]),xi=Double.parseDouble(r[21]);
     double yo=Double.parseDouble(r[22]),yi=Double.parseDouble(r[23]);
     var O1=mark(up,xo,yo-1);var O2=mark(up,xo,yo+1);
     var I1=mark(up,xi,yi-1);var I2=mark(up,xi,yi+1);
     for(int i=0;i<=96;i++){
      param.setValue(i+398);model.update();
      b=ImageIO.read(new File((rev==11?"oldzoom":"zoom")+(398+i)+".png"));
      if(rev==12&&side==0){
       var view=new BufferedImage(480,288,1);var g=view.createGraphics();
       g.setColor(new Color(244,246,250));g.fillRect(0,0,480,288);
       g.drawImage(ImageIO.read(new File("oldzoom"+(398+i)+".png")),0,0,null);g.drawImage(b,0,144,null);g.dispose();
       ImageIO.write(view,"png",dir.resolve("eye/frames/"+i+".png").toFile());
      }
      double px=pupil.x(),py=pupil.y(),uy=U.y(),ly=L.y();
      var hi=line(px,uy,true);var lo=line(px,ly,false);
      var outer=line(px+.59*((side==0?A:B).x()-px),uy+.65,true);
      var inner=line(px+.64*((side==0?B:A).x()-px),uy+.76,true);
      var left=line(px+.61*((side==0?C:D).x()-px),ly-.4,false);
      var right=line(px+.61*((side==0?D:C).x()-px),ly-.4,false);
      out.print(rev+","+i+","+(side==0?"left":"right"));
      for(double value:new double[]{px,py,A.x(),B.x(),B.x()-A.x(),C.x(),D.x(),D.x()-C.x(),uy,ly,ly-uy,outer[1],hi[1],inner[1],lo[1],left[1],right[1],hi[0],lo[0],(U2.y()-U1.y())/3,L2.y()-L1.y(),O2.y()-O1.y(),U2.y()-U1.y(),I2.y()-I1.y(),Double.parseDouble(r[19])*(L2.y()-L1.y())})
       out.print(Double.isFinite(value)?String.format(",%.3f",value):",");
      out.println();
     }
    }
   }
  }
  System.exit(0);
 }
}
