import java.io.*;
import javax.imageio.*;
import java.awt.image.*;
class Proof{public static void main(String[] args)throws Exception{
 var b=new BufferedImage(1100,420,1);var g=b.createGraphics();g.setColor(java.awt.Color.WHITE);g.fillRect(0,0,1100,420);int x=0;
 for(var n:"right45 right135 left135 left45".split(" ")){
 var im=ImageIO.read(new File("art/"+n+".png"));g.drawImage(im,x,205,x+275,415,358,1350,633,1560,null);x+=275;}
 x=0;for(var n:"right135 back left135".split(" ")){
 var im=ImageIO.read(new File("art/"+n+".png"));for(int a:new int[]{253,568}){g.drawImage(im,x,0,x+180,200,a,760,a+180,960,null);x+=180;}}
 ImageIO.write(b,"png",new File("proof.png"));
 }}
