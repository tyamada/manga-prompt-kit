package fresh;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import java.io.*;
import javax.imageio.*;
public class Board{
 public static void main(String[] args)throws Exception{
 var b=new BufferedImage(900,1100,1);var g=b.createGraphics();
 g.setColor(new Color(0x172537));g.fillRect(0,0,900,1100);
 g.setFont(new Font("Meiryo",1,18));g.setColor(Color.WHITE);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.drawString("原画",295,28);g.drawString("改訂30",656,28);
 int y=43;
 for(int[] q:new int[][]{{64,210,36},{17,420,120},{72,470,220},{80,275,685},{50,40,885}}){
 int f=q[0],x=q[1],v=q[2];
 g.setColor(Color.WHITE);g.drawString(String.format(java.util.Locale.ROOT,"%.3f s",f/30.),8,y+99);
 for(int j=0;j<2;j++){
 int left=101+j*399;
 g.setColor(new Color(0xf2f6fa));g.fillRect(left,y,391,202);
 var a=ImageIO.read(new File((j==0?"art":"ZoomHair")+(398+f)+".png"));
 g.drawImage(a,left,y,left+391,y+202,x,v,x+391,v+202,null);
 }
 y+=211;
 }
 g.dispose();ImageIO.write(b,"png",Path.of(args[0],"board.png").toFile());
 }
}
