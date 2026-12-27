package fresh;
import java.nio.file.*;
import java.io.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.util.*;
public class Seam {
 static boolean skin(int c){return (c>>16&255)>153&&(c>>16&255)-(c&255)>10;}
 static double[] measure(BufferedImage a,int x1,int x2,int y1,int y2){
  int count=0,rows=0;
  for(int y=y1;y<y2;y++){
   int before=count;
   for(int x=x1;x<x2;x++){
    int c=a.getRGB(x,y);
    if((c>>16&255)>136)continue;
    boolean l=false,r=false;
    for(int d=1;d<=18;d++){
     l|=skin(a.getRGB(x-d,y));r|=skin(a.getRGB(x+d,y));
    }
    if(l&&r)count++;
   }
   if(before<count)rows++;
  }
  return new double[]{count/9.,rows/3.};
 }
 public static void main(String[] args)throws Exception{
  var root=Path.of(args[0]);
  try(var out=new PrintWriter(root.resolve("seams.csv").toFile())){
   out.println("frame,revision,leftDarkArea,leftRowHeight,rightDarkArea,rightRowHeight");
   for(int i=0;i<97;i++){
    var a=ImageIO.read(root.resolve("ears/"+i+".png").toFile());
    for(int j=0;j<3;j++){
     int shift=440*j+4-174;
     var l=measure(a,shift+257,shift+324,286-232,343-232);
     var r=measure(a,shift+455,shift+515,310-232,359-232);
     out.printf(Locale.ROOT,"%d,%s,%.3f,%.3f,%.3f,%.3f%n",i,new String[]{"art","26","27"}[j],l[0],l[1],r[0],r[1]);
    }
   }
  }
 }
}
