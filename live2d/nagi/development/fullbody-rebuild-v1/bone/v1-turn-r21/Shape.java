package fresh;
import java.nio.file.*;
import java.util.*;
import java.io.*;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
public class Shape {
 static double[] read(BufferedImage im){
  double[] v=new double[16];int k=0;
  for(int y:new int[]{10,27,46,70,140,165,182,192})for(int s:new int[]{-1,1}){
   ArrayList<Double> pts=new ArrayList<>();
   for(int j=y*3-6;j<=y*3+6;j++){
    for(int x=128*3;x>0;x--)if(Hair.hair(im.getRGB(390+s*x,j))&&Hair.hair(im.getRGB(390+s*(x-1),j))){pts.add(x*s/3.);break;}
   }
   v[k++]=Hair.med(pts);
  }
  return v;
 }
 public static void main(String[] args)throws Exception{
  Path d=Path.of(args[0]);var lines=Files.readAllLines(d.resolve("frames.csv"));var x=new double[97][16];
  try(var log=new PrintWriter(d.resolve("edge20.csv").toFile())){
   log.println("frame,L10,R10,L27,R27,L46,R46,L70,R70,L140,R140,L165,R165,L182,R182,L192,R192");
   for(int i=0;i<97;i++){
    var r=lines.get(i+1).split(",");
    double[] a=read(ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile())),b=read(ImageIO.read(new File("ZoomOldHair"+(398+i)+".png")));
    for(int j=0;j<16;j++)x[i][j]=Math.max(-14,Math.min(14,a[j]-b[j]));
   }
   for(int i=0;i<97;i++){
    log.print(i);
    for(int j=0;j<16;j++){
     double s=0,n=0;
     for(int k=Math.max(0,i-3);k<=Math.min(96,i+3);k++){double w=4-Math.abs(i-k);if(Double.isFinite(x[k][j])){s+=w*x[k][j];n+=w;}}
     log.printf(Locale.ROOT,",%.3f",s/Math.max(1,n));
    }
    log.println();
   }
  }
 }
}
