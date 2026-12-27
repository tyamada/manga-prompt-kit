package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class TurnSequence {
 public static void main(String[] args)throws Exception{
 Path d=Path.of(args[0]);var frames=Files.readAllLines(d.resolve("frames.csv"));
 var out=new BufferedImage(1100,840,1);var g=out.createGraphics();g.setColor(new Color(228,239,250));g.fillRect(0,0,1100,840);
 g.setFont(new Font("Meiryo",1,16));g.setColor(new Color(26,51,82));
 int col=0; for(int i:new int[]{12,15,23,32,35,62,64,72,80,83}){for(int j=0;j<2;j++){
 var f=frames.get(i+1).split(",");
 var im=ImageIO.read(j==0?d.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile():new File("ZoomHair"+(398+i)+".png"));
 int x=col%5*220,y=(col/5*2+j)*210,l=i<50?103:467;
 g.drawString((f[1]+" s")+"   "+new String[]{"原画","改訂31"}[j],x+20,y+24);
 g.drawImage(im,x+2,y+32,x+218,y+208,l,210,l+216,386,null);
 }
 col++;} g.dispose();ImageIO.write(out,"png",d.resolve("sequence.png").toFile());
 }
}
