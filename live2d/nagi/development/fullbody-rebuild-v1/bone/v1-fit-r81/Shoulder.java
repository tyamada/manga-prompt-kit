package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
class Shoulder extends Audit{
 static int top(BufferedImage b,int x){
  int run=0;for(int y=219;y<=270;y++){
   int p=b.getRGB(x,y),r=p>>16&255,g=p>>8&255,h=p&255;
   if(g>164&&g<240&&h>=g+5&&h<g+34&&h>=r+2&&r>=g-1){if(++run==5)return y-4;}else run=0;
  }
  return 271;
 }
 static String profile(BufferedImage b,int center){
  int peak=0,x0=0,y0=0;
  for(int x=center-5;x<=center+5;x++){
   int y=top(b,x),v=Math.min(top(b,x-6),top(b,x+6))-y;
   if(v>peak){peak=v;x0=x;y0=y;}
  }
  return peak+","+x0+","+y0;
 }
 public static void main(String[] args)throws Exception{
  root=new File(args[0]);var old=Path.of(args[1]);
  var dir=file("../../artwork/explain-v3");var refs=new TreeMap<Integer,Ref>();
  for(var line:Files.readAllLines(new File(dir,"views.csv").toPath())){
   var row=line.split(",");if(!row[6].equals("0"))continue;var r=new Ref(dir,row);refs.putIfAbsent(2*r.frame,r);
  }
  try(var out=new PrintWriter(file("shoulder.csv"))){
   out.println("sample,art,version,rightPeak,rightX,rightY,leftPeak,leftX,leftY");
   BufferedImage art=null;Ref cache=null;
   for(int i=0;i<=168;i++){
    int l=refs.floorKey(i),h=refs.ceilingKey(i);var r=refs.get(i-l<=h-i?l:h);
    if(r!=cache){cache=r;art=r.read();}
    var imgs=new BufferedImage[]{art,flat(ImageIO.read(old.resolve("before"+i+".png").toFile())),flat(ImageIO.read(new File("after"+i+".png")))};
    for(int z=0;z<3;z++)out.println(i+","+r.id+","+new String[]{"art","r80","r81"}[z]+","+profile(imgs[z],177)+","+profile(imgs[z],343));
   }
  }
 }
}
