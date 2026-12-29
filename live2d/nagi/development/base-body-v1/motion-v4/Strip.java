import javax.imageio.*;import java.awt.*;import java.awt.image.*;import java.io.*;
class Strip{public static void main(String[] args)throws Exception{
var b=new BufferedImage(1260,500,1);var g=b.createGraphics();g.setColor(Color.white);g.fillRect(0,0,1260,500);g.setColor(Color.black);
for(int f=40;f<=46;f++)for(int i=0;i<2;i++){int x=180*(f-40),y=i*250;var a=ImageIO.read(new File((i==0?"../motion-v3/":"")+"art/wave-0"+f+"-front.png"));g.drawImage(a,x,y+20,x+180,y+250,89,202,419,626,null);g.drawString("v"+(3+i)+"  F"+f,x+10,y+16);}
ImageIO.write(b,"png",new File("strip.png"));}}
