package fresh;
import com.live2d.sdk.cubism.core.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
public class Track{
 static double scale=3718./930;
 static double x(float u){return 2048*u/scale;}
 static double y(float v){return (-2048*v+2048-3900)/scale+930;}
 record Pixel(int a,int b,int c,double u,double v){
  double at(float[] p,int axis){return p[a+axis]*(1-u-v)+p[b+axis]*u+p[c+axis]*v;}
 }
 record Piece(CubismDrawableView d,ArrayList<Pixel> pts){}
 public static void main(String[] args)throws Exception{
  try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void run(Path dir)throws Exception{
  var art=dir.resolve("../../artwork/parts-v1");
  var moc=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-fit-r80/viewer/Nagi.moc3")));
  Motion.load(dir.resolve("../v1-fit-r80"));var model=moc.instantiateModel();var param=model.findParameterView("ParamBoneFrame");
  param.setValue(0);model.update();
  var pieces=new ArrayList<Piece>();
  for(String line:Files.readAllLines(art.resolve("manifest.csv")).subList(1,338)){
   var r=line.split(",");String name=r[1];
   if(!name.matches("(Swap_.*|Finger_.*|Shoulder_.*|Elbow_.*|HandBack_.*|Wrist_.*|Chin|Nose|Iris_.*|Ear_.*|Lip.*|Hair_Crown_.*|Hair_LongSide_.*|Hair_BangLong_C|Cuff_.*|Knee_.*|Pleat_5|Brow_.*|LashUpper_.*|LashLower_.*)"))continue;
   var image=ImageIO.read(art.resolve("parts/"+r[2]+"/"+name+".png").toFile());
   int left=Integer.parseInt(r[5])-320,top=Integer.parseInt(r[6])-51;
   var d=model.findDrawableView(name);var p=d.getVertexPositions();var ix=d.getIndices();
   var pts=new ArrayList<Pixel>();
   for(int j=0;j<image.getHeight();j++)for(int i=0;i<image.getWidth();i++){
    if((image.getRGB(i,j)>>>24)<100)continue;
    for(int h=0;h<ix.length;h+=3){
     int a=ix[h]*2,b=ix[h+1]*2,c=ix[h+2]*2;
     double X=x(p[a]),Y=y(p[a+1]),q=left+i+.5-X,r0=top+j+.5-Y;
     double bx=x(p[b])-X,by=y(p[b+1])-Y,cx=x(p[c])-X,cy=y(p[c+1])-Y,det=bx*cy-by*cx;
     double u=(q*cy-r0*cx)/det,v=(bx*r0-by*q)/det;
     if(u>=-.0001&&v>=-.0001&&u+v<=1.0001){pts.add(new Pixel(a,b,c,u,v));break;}
    }
   }
   if(pts.size()==0){System.out.println("missing "+name);continue;}
   pieces.add(new Piece(d,pts));
  }
  try(var out=new PrintWriter("pixeltracks.csv")){
   out.println("total,name,opacity,x,y,xmin,ymin,xmax,ymax,tipX,tipY,count");
   for(int t=0;t<567;t++){
    Motion.apply(t,(key,v)->model.findParameterView(key).setValue(v));param.setValue(t);model.update();
    for(var piece:pieces){
     var d=piece.d;if(t>0&&d.getOpacity()<.001)continue;
     var p=d.getVertexPositions();
     double minx=1e5,miny=1e5,maxx=-1e5,maxy=-1e5,sx=0,sy=0,tx=0,ty=0;
     int count=piece.pts.size(),k=0;
     for(var pt:piece.pts){
      double X=x((float)pt.at(p,0)),Y=y((float)pt.at(p,1));
      sx+=X;sy+=Y;minx=Math.min(minx,X);maxx=Math.max(maxx,X);miny=Math.min(miny,Y);maxy=Math.max(maxy,Y);
     }
     for(int i=count-1;i>=Math.floor(count*.85);i--){
      var pt=piece.pts.get(i);tx+=x((float)pt.at(p,0));ty+=y((float)pt.at(p,1));k++;
     }
     out.printf(Locale.ROOT,"%d,%s,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%d%n",t,d.getId(),d.getOpacity(),sx/count,sy/count,minx,miny,maxx,maxy,tx/k,ty/k,count);
    }
   }
  }
  System.out.println("PASS parts "+pieces.size());
 }
}
