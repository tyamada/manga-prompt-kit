import java.io.*;
import javax.imageio.*;
import java.awt.image.*;
class Proof{public static void main(String[] args)throws Exception{
 var b=new BufferedImage(960,780,1);var g=b.createGraphics();g.setColor(java.awt.Color.WHITE);g.fillRect(0,0,960,780);int x=0;
 for(var n:"right135 left135".split(" ")){
 var im=ImageIO.read(new File("art/"+n+".png"));for(int a:new int[]{305,565}){g.drawImage(im,x,0,x+240,360,a,780,a+120,960,null);x+=240;}}
 x=0;for(var n:"right45 left45".split(" ")){
 var im=ImageIO.read(new File("art/"+n+".png"));g.drawImage(im,x,360,x+480,780,376,160,616,370,null);x+=480;}
 ImageIO.write(b,"png",new File("proof.png"));
 }}
