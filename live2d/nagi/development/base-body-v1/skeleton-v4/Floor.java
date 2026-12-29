import java.io.*;
import javax.imageio.*;
import java.nio.file.*;
class Floor{
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter("floor.csv")){
 out.println("view,point,x,projected_y,lowest_opaque_y,delta_px");
 for(var n:"front right45 right90 right135 back left135 left90 left45".split(" ")){
 var im=ImageIO.read(new File(n.equals("front")?"../front-v1/idle.png":"art/"+n+".png"));
 for(String line:Files.readAllLines(Path.of("projection.csv"))){
 String[] r=line.split(",");
 if(!r[0].equals(n)||!r[1].contains("Floor"))continue;
 int x=(int)Math.round(Double.parseDouble(r[3])),y=1585;
 while(y>1400&&im.getRGB(x,y)>=0)y--;
 out.println(n+","+r[1]+","+x+",1530,"+y+","+(1530-y));
 }
 }}}
}
