import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
class Exposure extends Detail {
 public static void main(String[] args)throws Exception{
 for(int i=0;i<8;i++){
 var o=new BufferedImage(960,275,1);var g=page(o);var ref=read(i,0);
 for(int v=0;v<=1;v++){
 var p=new BufferedImage[5];
 for(int k=1;k<=4;k++){
 String path=(k==1?"":"layers/")+layers[k];
 p[k]=v==0?old(i,path):ImageIO.read(new File(root,path+"/"+dirs[i]+".png"));}
 for(int dx:new int[]{-4,4}){
 int u=240*(v*2+(dx==4?1:0));
 g.drawImage(ref,u,0,u+240,275,200,65,440,340,null);
 g.setColor(new Color(240,245,255,146));g.fillRect(u,0,240,275);
 for(int y=65;y<340;y++)for(int x=200;x<440;x++){
 if((p[3].getRGB(x,y)>>>24)<190||(p[3].getRGB(x-dx,y)>>>24)>100||covered(p,x,y)||!dark(ref.getRGB(x,y)))continue;
 int c=p[1].getRGB(x,y);
 o.setRGB(u+x-200,y-65,seam(ref,x,y,dx<0?1:-1)?0xde003d:skin(c)?0xef8300:opaque(c)?0x007f87:0x5941bf);
 }
 }}
 g.dispose();
 save(o.getSubimage(0,0,960,275),"exposure/"+dirs[i]);
 }}
}
