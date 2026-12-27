package fresh;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
public class Board{
 public static void main(String[] args)throws Exception{
 Path d=Path.of(args[0]);var b=new BufferedImage(1120,934,1);var g=b.createGraphics();
 g.setColor(new Color(0x172537));g.fillRect(0,0,1120,934);
 g.setFont(new Font("Meiryo",1,18));g.setColor(Color.WHITE);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.drawString("原画",230,30);g.drawString("改訂29",560,30);g.drawString("改訂29　髪を非表示",843,30);
 int y=44;
 for(int[] q:new int[][]{{23,154,188},{64,80,207},{72,159,191},{50,117,337}}){
 int f=q[0],x=q[1],v=q[2];
 g.drawString(String.format(java.util.Locale.ROOT,"%.3f s",f/30.),6,y+109);
 var a=ImageIO.read(d.resolve("views/"+f+".png").toFile());
 for(int j=0;j<3;j++){int l=92+j*343,r=x+570*j;g.drawImage(a,l,y,l+338,y+216,r,v,r+338,v+216,null);}
 y+=222;
 }
 g.dispose();ImageIO.write(b,"png",d.resolve("board.png").toFile());
 }
}
