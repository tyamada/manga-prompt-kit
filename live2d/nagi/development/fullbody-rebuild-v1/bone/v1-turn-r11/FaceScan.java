package fresh;
import com.live2d.sdk.cubism.core.*;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.nio.file.*;
import java.util.*;
public class FaceScan {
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
 static int dx(double x){return (int)Math.round(cx+x*s);}
 static int dy(double y){return (int)Math.round(top+y*s);}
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
  if(pts.isEmpty()){out.println(","+part+",,,,,,,,,,,");return;}
  var ink=new ArrayList<Double>();var half=new ArrayList<Double>();
  double l=1e5,r=-1e5,t=1e5,u=-1e5;
  for(var h:pts){
   ink.add(h.ink);half.add(h.fwhm);
   l=Math.min(l,h.x);r=Math.max(r,h.x);t=Math.min(t,h.y);u=Math.max(u,h.y);
   g.fillOval(dx(h.x)-1,dy(h.y)-1,3,3);
  }
  double width=r-l+(nose?median(half):1/s),heightPx=u-t+(nose?1/s:median(half));
  double vx=(l+r)/2,vy=(u+t)/2;
  g.drawRect(dx(vx-width/2)-2,dy(vy-heightPx/2)-2,(int)Math.round(width*s)+4,(int)Math.round(heightPx*s)+4);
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
  var dir=Path.of(args[0]);Files.createDirectories(dir.resolve("face/frames"));
  out=new PrintWriter(dir.resolve("face/measured.csv").toFile());
  out.println("rev,frame,part,x,y,width,height,ink,halfWidth,drawn,gaps,first,middle,last");
  s=3*3718./3720;cx=240;top=3*(975-930*3718./3720)-315;
  for(int rev=10;rev<=11;rev++){
   var model=CubismMoc.instantiate(Files.readAllBytes(dir.resolve((rev==10?"../v1-turn-r10/":"")+"viewer/Nagi.moc3"))).instantiateModel();
   var param=model.findParameterView("ParamBoneFrame");param.setValue(398);model.update();
   String[] ids={"Brow_R","Brow_L","Nose","LipUpper"},parts={"left","right","nose","mouth"};
   double[] x0={-15,27.5,2.84,3},y0={82.55,81.97,119.5,130.8},rad={8,10.5,1,7};
   var marks=new Measure.Mark[4][3];
   for(int j=0;j<4;j++)for(int h=-1;h<=1;h++)marks[j][h+1]=Measure.mark(model.findDrawableView(ids[j]),x0[j]+rad[j]*h,y0[j]);
   for(int i=0;i<97;i++){
    param.setValue(i+398);model.update();
    b=ImageIO.read(new File((rev==10?"ZoomOld":"Zoom")+"Face"+(398+i)+".png"));
    var im=new BufferedImage(960,264,1);g=im.createGraphics();
    g.drawImage(b,0,0,null);g.translate(480,0);g.drawImage(b,0,0,null);
    for(int j=0;j<4;j++){
     var m=marks[j];int y=(int)Math.round(3*m[1].y()-190);
     int l=(int)Math.round(225+3*m[0].x()),r=(int)Math.round(225+3*m[2].x());
     int ext=j==2?9:j==3?4:3;
     g.setColor(j<2?Color.CYAN:j==2?Color.GREEN:Color.MAGENTA);
     out.print(rev+","+i);scan(parts[j],l-ext,r+ext,y,j==2?44:j==3?12:14,j==2,j<2);
    }
    g.dispose();
    if(rev==10)ImageIO.write(im,"png",new File("prev"+i+".png"));
    else{
     var both=new BufferedImage(960,528,1);g=both.createGraphics();g.drawImage(ImageIO.read(new File("prev"+i+".png")),0,0,null);g.drawImage(im,0,264,null);g.dispose();
     ImageIO.write(both,"png",dir.resolve("face/frames/"+i+".png").toFile());
    }
   }
  }
  out.close();
 }
}
