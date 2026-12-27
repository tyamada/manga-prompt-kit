package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class SeparationBoard {
 public static void main(String[] args)throws Exception{
 Path d=Path.of(args[0]);var frames=Files.readAllLines(d.resolve("frames.csv"));
 var out=new BufferedImage(612,682,1);var g=out.createGraphics();g.setColor(new Color(228,239,250));g.fillRect(0,0,612,682);
 g.setFont(new Font("Meiryo",1,16));g.setColor(new Color(26,51,82));
 for(int i:new int[]{23,72})for(int j=0;j<3;j++){
 var f=frames.get(i+1).split(",");
 var im=ImageIO.read(j==0?d.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile():new File((j==1?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
 int x=j*204,y=i==23?0:341,l=i==23?98:482;
 g.drawString((i==23?"0.767 s":"2.400 s")+"   "+new String[]{"原画","改訂31","改訂32"}[j],x+20,y+24);
 g.drawImage(im,x+2,y+35,x+202,y+337,l,125,l+200,427,null);
 }
 g.dispose();ImageIO.write(out,"png",d.resolve("separation.png").toFile());
 }
}
