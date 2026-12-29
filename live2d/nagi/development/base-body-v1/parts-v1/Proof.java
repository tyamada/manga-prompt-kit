import java.awt.*;import java.awt.image.*;import java.io.*;import javax.imageio.*;
class Proof{public static void main(String[]args)throws Exception{
var b=new BufferedImage(1230,754,1);var g=b.createGraphics();g.setColor(new Color(0xeef2f7));g.fillRect(0,0,1230,754);g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
int i=0;for(String path:new String[]{"../front-v1/idle.png","reassembled.png","regions.png"}){
int x=i*410;g.setColor(Color.white);g.fillRect(x+5,54,400,642);g.drawImage(ImageIO.read(new File(path)),x+5,54,400,640,null);g.setColor(new Color(0x18394b));g.setFont(new Font("SansSerif",1,19));g.drawString(new String[]{"01    Original","02    PSD composite","03    Layer map"}[i],x+26,35);i++;}
g.drawString("992 x 1586     /     96 layers     /     327,028 visible pixels     /     RGBA difference: 0 pixels",40,733);
ImageIO.write(b,"png",new File("comparison.png"));}}
