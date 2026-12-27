import java.io.*;
import javax.imageio.ImageIO;
public class Masks{
 public static void main(String[] a)throws Exception{
 try(var o=new BufferedOutputStream(new FileOutputStream(a[0]))){
 for(String group:"side bangs back".split(" "))for(String v:"front right45 right90 right135 back left135 left90 left45".split(" ")){
 var im=ImageIO.read(new File("../../artwork/N0278/hair-8views-v14/layers/"+group+"/"+v+".png"));
 if(im.getWidth()!=640||im.getHeight()!=1024)throw new IOException(im.getWidth()+"x"+im.getHeight());
 for(int y=0;y<1024;y++)for(int x=0;x<640;x++)o.write(im.getRGB(x,y)>>>24);
 }}}
}
