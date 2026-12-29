import java.awt.*;import java.io.*;import java.nio.file.*;import java.awt.image.*;import javax.imageio.*;
class Hands{
public static void main(String[] args)throws Exception{
var b=new BufferedImage(1050,550,1);var g=b.createGraphics();g.setColor(Color.white);g.fillRect(0,0,1050,550);g.setColor(Color.darkGray);g.setFont(new Font("SansSerif",1,17));g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
int y=0;for(String id:new String[]{"wave-041","explain-025"}){
boolean w=y==0;
int x=0;
for(String dir:new String[]{"../motion-v4/",""}){
var a=ImageIO.read(new File(dir+"art/"+id+"-front.png"));
int u=w?138:210,v=w?358:610;
g.drawString(id+"   /   "+(x==0?"v4":"v5"),x+12,y+20);
g.drawImage(a,x,y+25,x+350,y+275,u,v,u+210,v+150,null);x+=350;
}
var a=ImageIO.read(new File("../motion-v4/"+(w?"wave":"explain")+".jpg"));
int u=w?720:1080,v=w?101:167;
g.drawString("Reference",x+12,y+20);g.drawImage(a,x,y+25,x+350,y+275,u,v,u+105,v+75,null);y+=275;
}
ImageIO.write(b,"png",new File("hands.png"));}}
