import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
import java.io.*;
class Zoom extends Detail {
 public static void main(String[] args)throws Exception{
 for(int i:new int[]{3,5,6,7}){
 String name=dirs[i];
 boolean rear=i<6;
 var o=new BufferedImage(1080,720,1);var g=page(o);
 for(int v=0;v<2;v++){
 var m=ImageIO.read(new File(root,"motion/"+name+".png"));
 for(int j=0;j<3;j++){
 int x=320*j+(i==3?174:i==5?66:i==6?76:85),y=v*300+(rear?141:75);
 if(!rear){
 m=j==0?read(i,0):j==1?old(i,"stack"):ImageIO.read(new File(root,"stack/"+name+".png"));
 x=(i==6?236:245);y=v*48+108;
 }
 g.drawImage(m,j*360,v*360,j*360+360,v*360+360,x,y,x+96,y+96,null);
 }}
 g.dispose();save(o,"zoom/"+name);
 }}
}
