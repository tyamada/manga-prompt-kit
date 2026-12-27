package fresh;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;
public class EarBase {
 public static void main(String[] args)throws Exception{
  var root=Path.of(args[0]);
  for(int[] pick:new int[][]{{23,319,371},{64,89,72},{72,117,98}}){
   var a=ImageIO.read(root.resolve("ears/"+pick[0]+".png").toFile());
   for(int j=0;j<3;j++){
    int mid=440*j+pick[j==0?1:2];int[] v=new int[41];
    for(int k=0;k<41;k++)for(int y=50;y<134;y++){
     int c=a.getRGB(mid+k-20,y);
     if((c>>16&255)>155&&(c>>16&255)-(c&255)>12)v[k]=y;
    }
    Arrays.sort(v);System.out.printf(Locale.ROOT,"%d,%d,%d,%.2f%n",pick[0],j,mid,88+(v[36]-32)/3.);
   }
  }
 }
}
