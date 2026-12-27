package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Focus {
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]);var rows=Files.readAllLines(root.resolve("frames.csv"));
  var im=new BufferedImage(1296,1260,1);var g=im.createGraphics();
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  g.setColor(new Color(0x16283f));g.fillRect(0,0,im.getWidth(),im.getHeight());
  g.setFont(new Font("Meiryo",1,21));g.setColor(Color.WHITE);
  for(int i=0;i<3;i++)g.drawString(new String[]{"参照原画","改訂22","改訂23"}[i],172+428*i,31);
  int h=51;
  for(int[] a:new int[][]{{64,180,280,192},{20,180,265,196},{75,180,0,170},{23,180,110,200},{80,0,485,200}}){
   var r=rows.get(a[0]+1).split(",");
   g.setColor(Color.WHITE);g.drawString(r[1]+" 秒　"+r[2]+"　"+switch(a[0]){case 64->"左頬から顎先";case 20->"右頬と耳前";case 75->"頭頂";case 23->"前髪";default->"左肩と後ろ髪";},12,h+20);
   h+=30;
   for(int j=0;j<3;j++){
    File f=j==0?root.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile():new File((j==1?"ZoomOld":"Zoom")+"Hair"+r[0]+".png");
    int x=10+j*428;
    g.setColor(new Color(242,246,250));g.fillRect(x,h,420,a[3]);
    g.drawImage(ImageIO.read(f),x,h,x+420,h+a[3],a[1],a[2],a[1]+420,a[2]+a[3],null);
   }
   h+=a[3]+14;
  }
  g.dispose();ImageIO.write(im,"png",root.resolve("focus.png").toFile());
 }
}
