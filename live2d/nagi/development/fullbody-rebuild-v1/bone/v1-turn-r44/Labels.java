package fresh;
import java.awt.*;import java.awt.image.*;import javax.imageio.*;import java.io.*;
class Labels{
 public static void main(String[] args)throws Exception{
 var img=new BufferedImage(1560,60,1);var g=img.createGraphics();g.setColor(new Color(0x17263c));g.fillRect(0,0,1560,60);g.setFont(new Font("Meiryo",1,26));g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);g.setColor(Color.WHITE);
 int x=195;for(String s:new String[]{"参照原画","改訂43","改訂44","原画との差（改訂44）"}){g.drawString(s,x-g.getFontMetrics().stringWidth(s)/2,40);x+=390;}g.dispose();ImageIO.write(img,"png",new File("header.png"));}}
