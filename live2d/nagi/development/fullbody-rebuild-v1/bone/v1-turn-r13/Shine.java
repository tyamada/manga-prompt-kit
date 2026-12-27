package fresh;
import java.nio.file.*;
import java.io.*;
import javax.imageio.ImageIO;
import java.util.*;
public class Shine{
 static double[] read(File file,double s,double x0,double y0,double x,double y,double rx,double ry)throws Exception{
  var im=ImageIO.read(file);
  double mass=0,mx=0,my=0,l=999,r=-999,u=999,b=-999;
  for(int j=(int)(y0+s*(y-ry));j<y0+s*(y+Math.min(3,ry));j++){
   for(int i=(int)(x0+s*(x-rx));i<x0+s*(x+rx);i++){
    int rgb=im.getRGB(i,j);
    int red=rgb>>16&255,green=rgb>>8&255,blue=rgb&255;
    if(red<240||green<225||blue<216)continue;
    double X=(i+.5-x0)/s,Y=(j+.5-y0)/s;
    if(s==6&&Y<105&&Math.abs(X-x)>5.5)continue;
    double w=blue-215;
    mass+=w;mx+=X*w;my+=Y*w;l=Math.min(X,l);r=Math.max(X,r);u=Math.min(Y,u);b=Math.max(Y,b);
   }
  }
  return mass==0?null:new double[]{mx/mass,my/mass,r-l+1/s,b-u+1/s};
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);Path dir=Path.of(args[0]);
  var rows=Files.readAllLines(dir.resolve("face/all.csv"));var h=Arrays.asList(rows.get(0).split(","));
  var models=new ArrayList<com.live2d.sdk.cubism.core.CubismModel>();
  var points=new ArrayList<Measure.Mark>();
  for(String path:new String[]{"../v1-turn-r12/",""}){
   var model=com.live2d.sdk.cubism.core.CubismMoc.instantiate(Files.readAllBytes(dir.resolve(path+"viewer/Nagi.moc3"))).instantiateModel();
   model.findParameterView("ParamBoneFrame").setValue(398);model.update();models.add(model);points.add(Measure.mark(model.findDrawableView("Nose"),2.5,114.4));
  }
  try(var out=new PrintWriter(dir.resolve("shine.csv").toFile())){
   out.println("frame,time,art,offset,source,x,y,width,height");
   for(int i=0;i<97;i++){
    var p=rows.get(3+i*4).split(",",-1);
    for(String src:new String[]{"Art","12","13"}){
     boolean art=src.equals("Art");
     double s=art?6:3*3718./3720;
     File file=art?dir.resolve("../v1-turn-r10/face-art/"+p[2]+".png").toFile():new File((src.equals("12")?"ZoomOld":"Zoom")+"Face"+(398+i)+".png");
     double x=Double.parseDouble(p[h.indexOf("x"+src)]),y=Double.parseDouble(p[h.indexOf("y"+src)]),height=Double.parseDouble(p[h.indexOf("height"+src)]);
     if(!art){
      int idx=src.equals("12")?0:1;var model=models.get(idx);model.findParameterView("ParamBoneFrame").setValue(398+i);model.update();
      x=points.get(idx).x();y=points.get(idx).y();
     }
     var v=read(file,s,art?450:240,art?-390:3*(975-930*3718./3720)-315,x,y,art?5.6:1.7,art?(height>6?5.9:9):1.8);
     out.print(i+","+p[1]+","+p[2]+","+p[3]+","+src);
     if(v==null)out.print(",,,,");else for(double a:v)out.printf(",%.3f",a);out.println();
    }
   }
  }
 }
}
