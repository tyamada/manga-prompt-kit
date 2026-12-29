import java.io.*;
import javax.imageio.*;
class Mask{
 public static void main(String[] args)throws Exception{
 try(var out=new BufferedOutputStream(new FileOutputStream(args[0]))){
 for(var n:"front right45 right90 right135 back left135 left90 left45".split(" ")){
 var im=ImageIO.read(new File(n.equals("front")?"../front-v1/idle.png":"art/"+n+".png"));
 for(int y=0;y<1586;y++)for(int x=0;x<992;x++)out.write(im.getRGB(x,y)<0?1:0);
 }}}
}
