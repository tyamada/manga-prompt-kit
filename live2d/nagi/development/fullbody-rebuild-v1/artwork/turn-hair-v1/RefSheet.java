import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
class RefSheet{
 public static void main(String[]args)throws Exception{
 for(int i=0;i<=96;i+=3){
 String name=String.format("f%03d.png",i);
 int w=420,h=504;
 var im=new BufferedImage(w*3,h*2,1);var g=im.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 for(int k=0;k<6;k++){
 var a=ImageIO.read(new File(Plates.parts[k]+"/"+name));g.drawImage(a,w*(k%3),h*(k/3),w,h,null);}
 g.dispose();ImageIO.write(im,"png",new File(args[0],name));}
 }}
