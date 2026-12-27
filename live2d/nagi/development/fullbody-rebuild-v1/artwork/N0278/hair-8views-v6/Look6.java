import java.io.*;import java.awt.*;import java.awt.image.*;import javax.imageio.*;
class Look6 extends Locks{
 public static void main(String[] args)throws Exception{
 for(int i:new int[]{0,1,2,3,5,6,7}){
 var o=new BufferedImage(1200,800,1);var g=page(o);var m=ImageIO.read(new File(root,"motion/"+dirs[i]+".png"));
 for(int row=0;row<=1;row++)for(int col=0;col<3;col++){
 int x=col*320+new int[]{75,110,124,189,76,71,119,138}[i],y=row*300+(i==3?180:i==5?109:85);
 g.drawImage(m,col*400,row*400,col*400+400,row*400+400,x,y,x+64,y+64,null);}
 save(o,"zoom/"+dirs[i]);}
 }}
