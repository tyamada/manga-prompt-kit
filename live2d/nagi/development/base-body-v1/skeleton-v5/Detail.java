import java.io.*;
import javax.imageio.*;
import java.awt.*;
import java.awt.image.*;
class Detail{
 public static void main(String[] args)throws Exception{
 var sheet=new BufferedImage(1200,8*260,1);var h=sheet.createGraphics();int i=0;
 for(var n:"front right45 right90 right135 back left135 left90 left45".split(" ")){
 int y=i++*260;
 var im=ImageIO.read(new File(n+".png"));
 h.drawImage(im,0,y,300,y+260,346,80,646,340,null);
 h.drawImage(im,300,y,800,y+260,246,730,746,990,null);
 h.drawImage(im,800,y,1200,y+260,296,1326,696,1586,null);
 h.setColor(Color.BLACK);h.drawString(n,10,y+22);h.drawLine(0,y,1200,y);
 }
 ImageIO.write(sheet,"png",new File("detail.png"));
 }}
