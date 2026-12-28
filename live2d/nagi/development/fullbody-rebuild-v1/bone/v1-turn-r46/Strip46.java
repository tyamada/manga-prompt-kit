package fresh;
import java.io.*;import java.awt.*;import java.awt.image.*;import javax.imageio.*;
class Strip46{
 public static void main(String[]args)throws Exception{
 var image=new BufferedImage(1440,916,1);var g=image.createGraphics();
 g.setColor(new Color(0xe3eaf2));g.fillRect(0,0,1440,916);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);g.setFont(new Font("Meiryo",1,20));
 g.setColor(new Color(0x152b41));g.fillRect(0,0,1440,51);g.setColor(Color.WHITE);
 int k=0;for(String s:new String[]{"改訂46　前のコマ","改訂45　中間","改訂46　中間","改訂46　次のコマ"})g.drawString(s,360*k++ +80,33);
 int y=51;
 for(int i:new int[]{0,22,47,71,94}){
 g.setColor(new Color(0x324861));g.drawString(i+" → "+(i+1)+"　｜　"+String.format(java.util.Locale.ROOT,"%.3f 秒",(i+.5)/30.),10,y+23);
 y+=30;k=0;
 for(String s:new String[]{"ZoomHair"+(398+i),"mid45_"+i,"mid46_"+i,"ZoomHair"+(399+i)}){
 var b=ImageIO.read(new File(s+".png"));
 if(s.startsWith("Zoom"))b=b.getSubimage(210,320,360,142);
 g.drawImage(b,360*k++,y,null);}
 y+=143;
 }g.dispose();ImageIO.write(image,"png",new File(args[0],"ink.png"));
 }}
