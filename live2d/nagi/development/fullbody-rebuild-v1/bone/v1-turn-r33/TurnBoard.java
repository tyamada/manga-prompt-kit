package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class TurnBoard{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 var b=new BufferedImage(1170,870,1);var g=b.createGraphics();
 g.setColor(new Color(0xe7f0fa));g.fillRect(0,0,1170,870);
 g.setColor(new Color(0x192b41));g.fillRect(0,0,1170,42);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.setFont(new Font("Meiryo",1,19));g.setColor(Color.WHITE);
 for(int j=0;j<3;j++)g.drawString(new String[]{"原画","改訂32","改訂33"}[j],390*j+155,28);
 int y=42;
 for(int i:new int[]{23,72}){
 var f=rows.get(i+1).split(",");
 for(int j=0;j<3;j++){
 var im=ImageIO.read(j==0?d.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile():new File((j==1?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
 g.drawImage(im,j*390,y,j*390+390,y+414,130,0,650,552,null);
 }
 g.setColor(new Color(0x192b41));g.drawString(f[1]+" s",4,y+32);g.drawLine(0,y+413,1170,y+413);y+=414;
 }
 g.dispose();ImageIO.write(b,"png",d.resolve("turn-board.png").toFile());
 }
}
