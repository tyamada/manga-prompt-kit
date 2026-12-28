package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
class Detail extends Audit {
 static boolean skin(int p){int r=p>>16&255,g=p>>8&255,h=p&255;return r>165&&r>g+12&&r>h+15;}
 static boolean cloth(int p){int r=p>>16&255,g=p>>8&255,h=p&255;return g>145&&g<240&&h>=g+5&&h>=r+2&&r>=g-4;}
 static String stats(BufferedImage im){
  int x0=200;
  for(int x=30;x<150;x++)for(int y=325;y<415;y++)if(skin(im.getRGB(x,y)))x0=Math.min(x0,x);
  int cols=0,holes=0,largest=0;
  for(int x=x0+10;x<=x0+22;x++){
   int bottom=0;
   for(int y=325;y<415;y++)if(skin(im.getRGB(x,y)))bottom=y;
   if(bottom==0)continue;
   int n=0,gap=0;
   for(int y=bottom;y>=bottom-33;y--){
    int p=im.getRGB(x,y);
    if(skin(p)){
     if(n>0&&gap>=7)break;if(n>0){holes+=gap;largest=Math.max(largest,gap);}
     gap=0;n++;
    }else if((p>>16&255)>215&&(p>>8&255)>215&&(p&255)>215)gap++;
   }
   if(n>0)cols++;
  }
  int edge=0,count=0;
  double rough=0;
  int[] q=new int[90];
  for(int x=115;x<205;x++){
   int b=0;
   for(int y=337;y<410;y++)if(cloth(im.getRGB(x,y)))b=y;
   q[x-115]=b;
  }
  for(int j=6;j<q.length-6;j++){
   if(Math.abs(q[j-6]-q[j+6])>22||q[j-6]<345||q[j+6]<345||q[j]<345)continue;
   int bend=Math.abs(2*q[j]-q[j-6]-q[j+6]);
   edge=Math.max(edge,bend);
   rough+=bend*.5;count++;
  }
  return String.format(Locale.ROOT,"%d,%d,%d,%.3f,%d,%.3f,%.2f",x0,cols,holes,holes/(double)Math.max(1,cols),largest,rough/Math.max(1,count),edge*.5);
 }
 public static void main(String[]args)throws Exception{
  root=new File(args[0]);var dir=file("../../artwork/explain-v3");var refs=new TreeMap<Integer,Ref>();
  for(var line:Files.readAllLines(new File(dir,"views.csv").toPath())){
   var row=line.split(",");if(!row[6].equals("0"))continue;var r=new Ref(dir,row);refs.putIfAbsent(2*r.frame,r);
  }
  try(var out=new PrintWriter(file("detail.csv"))){
   out.println("sample,seconds,art,version,tipX,columns,brightGapPixels,meanGapPx,maxGapPx,hemBendMean,hemBendPeak");
   for(int i=64;i<=104;i++){
    int l=refs.floorKey(i),h=refs.ceilingKey(i);var r=refs.get(i-l<=h-i?l:h);
    var imgs=new BufferedImage[]{r.read(),flat(ImageIO.read(new File("before"+i+".png"))),flat(ImageIO.read(new File("after"+i+".png")))};
    for(int z=0;z<3;z++)out.printf(Locale.ROOT,"%d,%.4f,%s,%s,%s%n",i,i/60.,r.id,new String[]{"art","r79","r80"}[z],stats(imgs[z]));
   }
  }
 }
}
