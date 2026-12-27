import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Strip {
 public static void main(String[] args)throws Exception{
  var rows=Files.readAllLines(Path.of("frames.csv"));
  for(int i=0;i<97;i++){
   var r=rows.get(i+1).split(",");
   var im=new BufferedImage(1920,664,1);
   var g=im.createGraphics();
   g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
   g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
   g.setColor(new Color(0x15283f));g.fillRect(0,0,1920,664);
   g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,24));
   g.drawString("瀬尾凪　顔の左右往復　　"+r[1]+" 秒　　"+r[2]+"　"+(r[3].equals("0")?"同時刻の原画":"参照時刻 "+r[3]+" コマ"),24,35);
   for(int j=0;j<4;j++){
    var f=j<2?new File("../v1-turn-r13/hair-art/"+(j==0?"N0278":r[2])+"-plain.png"):new File(args[0],(j==2?"ZoomOld":"Zoom")+"Hair"+r[0]+".png");
    int x=480*j+4;
    g.setColor(new Color(242,246,250));g.fillRect(x,50,472,565);
    g.drawImage(ImageIO.read(f),x,50,472,565,null);
    g.setColor(Color.WHITE);String label=new String[]{"待機原画","参照原画","改訂25","改訂26　髪40パーツ"}[j];
    g.drawString(label,x+236-g.getFontMetrics().stringWidth(label)/2,648);
   }
   g.dispose();ImageIO.write(im,"png",new File(args[0],"compareHair"+i+".png"));
   if(i==23||i==72)ImageIO.write(im,"png",new File("pilot"+i+".png"));
  }
 }
}
