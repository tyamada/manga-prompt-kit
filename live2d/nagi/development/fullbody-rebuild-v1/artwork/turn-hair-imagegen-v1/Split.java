import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import javax.imageio.ImageIO;
import java.util.*;
class Split {
 public static void main(String[] args)throws Exception{
  String[] parts={"full","bare","bangs","short","long","back"};
  for(String p:parts)new File(p).mkdirs();
  var proof=new BufferedImage(1260,11*336,1);
  var g=proof.createGraphics();
  g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
  int count=0;
  try(var log=new PrintWriter("verified.csv")){
   log.println("file,width,height,split_y,verified_png");
   for(int i=0;i<33;i++){
    String name=String.format("f%03d.png",i*3);
    var file=new File("sheets",name);
    if(!file.exists())continue;
    var im=ImageIO.read(file);
    int w=im.getWidth(),h=im.getHeight(),y=h/2,min=Integer.MAX_VALUE;
    for(int r=h*47/100;r<h*53/100;r++){
     int n=0;
     for(int x=0;x<w;x++)if((im.getRGB(x,r)>>8&255)<216)n++;
     int score=n*5+Math.abs(r-h/2);
     if(score<min){min=score;y=r;}
    }
    for(int k=0;k<6;k++){
     int x=w*(k%3)/3,b=k<3?0:y;
     var tile=im.getSubimage(x,b,w*(k%3+1)/3-x,k<3?y:h-y);
     var o=new File(parts[k],name);
     ImageIO.write(tile,"png",o);
     var a=ImageIO.read(o);
     int tw=tile.getWidth(),th=tile.getHeight();
     if(a.getWidth()!=tw||a.getHeight()!=th||!Arrays.equals(a.getRGB(0,0,tw,th,null,0,tw),tile.getRGB(0,0,tw,th,null,0,tw)))throw new IOException(o.toString());
    }
    log.printf("%s,%d,%d,%d,6%n",name,w,h,y);
    g.drawImage(im,i%3*420,i/3*336,420,336,null);
    count++;
   }
  }
  g.dispose();
  System.out.println(count);
  ImageIO.write(proof,"png",new File("preview.png"));
 }
}
