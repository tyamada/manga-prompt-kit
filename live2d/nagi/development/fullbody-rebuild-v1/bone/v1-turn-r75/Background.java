import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
class Background{
 public static void main(String[]args)throws Exception{
 var p=new BufferedImage(4*220,5*192+42,BufferedImage.TYPE_INT_RGB);
 var g=p.createGraphics();g.setColor(new Color(0x122033));g.fillRect(0,0,p.getWidth(),p.getHeight());
 g.setFont(new Font("Meiryo",1,16));g.setColor(Color.WHITE);
 String[] names={"原画 3.200秒","改訂74 3.183秒","改訂75 3.183秒","改訂74 0.017秒","改訂75 0.017秒"};
 String[] f={"../v1-turn-r13/hair-art/N0278-plain.png","mid74_95.png","mid75_95.png","mid74_0.png","mid75_0.png"};
 for(int i=0;i<5;i++){
 var a=ImageIO.read((i==0?Path.of(f[i]):Path.of(args[(i-1)%2],f[i])).toFile());
 int y=42+i*192;g.setColor(Color.WHITE);g.drawString(names[i],7,y+84);
 int j=0;for(int bg:new int[]{0xffffff,0xe5edf5,0x172239}){
 int x=220*(++j);if(i==0)g.drawString(new String[]{"白","動画の背景","濃紺"}[j-1],x+10,27);
 g.setColor(new Color(bg));g.fillRect(x,y,218,190);g.drawImage(a,x,y,x+218,y+190,345,318,454,413,null);g.setColor(Color.WHITE);}
 }
 g.dispose();ImageIO.write(p,"png",Path.of("background.png").toFile());
 }}
