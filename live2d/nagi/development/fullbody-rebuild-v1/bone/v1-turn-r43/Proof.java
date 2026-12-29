package fresh;
import java.io.*;
import javax.imageio.ImageIO;
import java.awt.*;
import java.awt.image.*;
class Proof {
 public static void main(String[] args)throws Exception{
  var out=new BufferedImage(1260,1516,1);var g=out.createGraphics();
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
  g.setColor(new Color(0xf2f6fa));g.fillRect(0,0,1260,1516);
  g.setColor(new Color(0x162b47));g.fillRect(0,0,1260,78);
  g.setFont(new Font("Meiryo",1,27));g.setColor(Color.WHITE);
  for(int i=0;i<3;i++)g.drawString(new String[]{"分割原画 v61","改訂42","改訂43"}[i],115+420*i,51);
  int y=84,n=0;
  for(int[] r:new int[][]{{63,437,279,228,176},{18,349,215,228,176},{66,350,120,228,176},{81,143,700,228,176}}){
   g.setColor(new Color(0x294965));g.setFont(new Font("Meiryo",1,20));g.drawString(new String[]{"後ろ髪　2.10 秒","短い横髪　0.60 秒","前髪　2.20 秒","長い横髪　2.70 秒"}[n++],24,y+24);
   for(int k=0;k<3;k++){
    var img=ImageIO.read(k==0?new File(args[0],String.format("../../artwork/turn-hair-imagegen-v61/composite/f%03d.png",r[0])):new File(k==1?System.getProperty("prior"):".","ZoomHair"+(r[0]+398)+".png"));
    int x=420*k+12;g.drawImage(img,x,y+34,x+396,y+340,r[1],r[2],r[1]+r[3],r[2]+r[4],null);
   }
   y+=358;
  }
  g.dispose();ImageIO.write(out,"png",new File(args[0],"proof.png"));
 }
}
