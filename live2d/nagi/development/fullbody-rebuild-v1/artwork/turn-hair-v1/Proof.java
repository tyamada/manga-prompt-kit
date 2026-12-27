import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
class Proof{
 public static void main(String[] args)throws Exception{
 int w=230,h=275;
 var im=new BufferedImage(w*6,h*args.length,1);var g=im.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 for(int i=0;i<args.length;i++)for(int k=0;k<6;k++){
 var a=ImageIO.read(new File(Plates.parts[k]+"/f"+args[i]+".png"));g.drawImage(a,w*k,h*i,w,h,null);}
 g.dispose();ImageIO.write(im,"png",new File(System.getProperty("java.io.tmpdir"),"nagi-turn-inspect.png"));}
}
