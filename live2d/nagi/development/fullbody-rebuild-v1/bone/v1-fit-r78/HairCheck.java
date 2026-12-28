package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class HairCheck{
 public static void main(String[] args)throws Exception{
  var root=Path.of(args[0]);var src=Path.of(args[1]);
  try(var out=new PrintWriter(root.resolve("crown.csv").toFile())){
   out.println("total,motion,x,y,hairArt,hair77,hair78,transparent77,transparent78");
   for(var line:Files.readAllLines(root.resolve("anchors-r1.csv"))){
    var r=line.split(",");if(!r[4].equals("crown"))continue;
    int x=(int)Math.round(256+Double.parseDouble(r[7])),y=(int)Math.round(45.5+Double.parseDouble(r[8]));
    int[] hair=new int[3],clear=new int[3];
    var paths=new Path[]{src.resolve(r[3]+".png"),src.resolve("before"+r[0]+".png"),Path.of("after"+r[0]+".png")};
    for(int i=0;i<3;i++){
     var im=ImageIO.read(paths[i].toFile());
     for(int u=x-36;u<x+36;u++)for(int v=y+16;v<y+66;v++){
      int p=im.getRGB(u,v),red=(p>>16)&255;
      if((p>>>24)<128)clear[i]++;
      else if((p&255)>red+8&&red<132)hair[i]++;
     }
    }
    out.println(r[0]+","+r[1]+","+x+","+y+","+hair[0]+","+hair[1]+","+hair[2]+","+clear[1]+","+clear[2]);
   }
  }
 }
}
