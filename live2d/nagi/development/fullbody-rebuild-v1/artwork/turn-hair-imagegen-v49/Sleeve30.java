import java.io.File;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
class Sleeve30 {
 static BufferedImage read(int v,String layer)throws Exception{
  return ImageIO.read(new File("../turn-hair-imagegen-v"+v+"/"+layer+"/f063.png"));
 }
 public static void main(String[] args)throws Exception{
  System.out.println("version,x,y,reference,bare,composite,hairLayersHere,changedHairPixels");
  for(int v:new int[]{48,49}){
   int here=0,changes=0;
   for(String layer:new String[]{"back","long","short","bangs"}){
    var a=read(29,"layers/"+layer);var b=read(v,"layers/"+layer);
    if((b.getRGB(624,810)>>>24)!=0)here++;
    for(int y=0;y<a.getHeight();y++)for(int x=0;x<a.getWidth();x++)
     if(a.getRGB(x,y)!=b.getRGB(x,y))changes++;
   }
   System.out.printf("%d,624,810,%08x,%08x,%08x,%d,%d%n",v,read(v,"full").getRGB(624,810),read(v,"bare").getRGB(624,810),read(v,"composite").getRGB(624,810),here,changes);
  }
 }
}
