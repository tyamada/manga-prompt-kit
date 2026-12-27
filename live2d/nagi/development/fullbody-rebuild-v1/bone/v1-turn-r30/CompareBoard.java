package fresh;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class CompareBoard{
 public static void main(String[] args)throws Exception{
 Path d=Path.of(args[0]);var b=new BufferedImage(1130,880,1);var g=b.createGraphics();
 g.setColor(new Color(0x172537));g.fillRect(0,0,1130,880);
 g.setFont(new Font("Meiryo",1,18));g.setColor(Color.WHITE);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.drawString("原画",230,30);g.drawString("改訂29",560,30);g.drawString("改訂30",905,30);
 int y=44;
 for(int[] q:new int[][]{{50,127,338},{23,160,202},{64,64,215},{72,120,340}}){
 int f=q[0],x=q[1],v=q[2];
 g.drawString(String.format(java.util.Locale.ROOT,"%.3f s",f/30.),6,y+105);
 var a=ImageIO.read(d.resolve("face-audit/views/"+f+".png").toFile());
 var old=ImageIO.read(d.resolve("../v1-turn-r29-face-audit/views/"+f+".png").toFile());
 for(int j=0;j<3;j++){int l=92+j*345,r=x+(j==0?0:570);g.drawImage(j==1?old:a,l,y,l+340,y+204,r,v,r+340,v+204,null);}
 y+=209;
 }
 g.dispose();ImageIO.write(b,"png",d.resolve("compare-board.png").toFile());
 }
}
