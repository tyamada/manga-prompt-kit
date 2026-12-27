package fresh;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class JawBoard{
 public static void main(String[] args)throws Exception{
  var root=Path.of(args[0]); var img=new BufferedImage(1140,902,1);var g=img.createGraphics();
  g.setColor(new Color(0x152438));g.fillRect(0,0,1140,902);
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,20));
  for(int j=0;j<3;j++)g.drawString(new String[]{"原画","改訂32","改訂33"}[j],231+340*j,32);
  int y=47;
  for(int f:new int[]{23,62,64,67,72}){
   BufferedImage a=ImageIO.read(root.resolve("ears/"+f+".png").toFile());
   g.setColor(Color.WHITE);g.drawString(String.format(java.util.Locale.ROOT,"%.3f s",f/30.),10,y+81);
   for(int j=0;j<3;j++){
    int c=j*440+220+(f==23?-69:f==62?38:67),x=114+j*340;
    g.drawImage(a,x,y,x+332,y+156,c-83,150,c+83,228,null);
   }
   y+=169;
  }
  g.dispose();ImageIO.write(img,"png",root.resolve("jaw-board.png").toFile());
 }
}
