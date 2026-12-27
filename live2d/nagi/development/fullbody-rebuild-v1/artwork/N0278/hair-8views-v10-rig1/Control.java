package testhair;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
class Control {
 public static void main(String[] args)throws Exception{
 int[][] crops={{7,243,271,0,-3},{2,375,300,0,2},{2,350,233,1,3},{6,303,168,1,-4},{3,393,348,0,4},{5,279,213,2,-4}};
 for(int n=0;n<2;n++){
 var out=new BufferedImage(1200,900,1);var g=out.createGraphics();
 for(int u=0;u<3;u++){
 var a=crops[n*3+u];var dir=Motion.dirs[a[0]];var temp=new File(System.getProperty("tempDir"),dir);
 var root=new File("../hair-8views-v10");
 var bare=Scan.read(root,"bare/"+dir);var under=new BufferedImage(640,1024,2);var pen=under.createGraphics();pen.drawImage(bare,0,0,null);
 for(String layer:a[0]==5||a[0]==3?new String[]{"bangs","back"}:new String[]{"back","bangs"})pen.drawImage(Scan.read(root,"layers/"+layer+"/"+dir),0,0,null);
 pen.dispose();var imgs=new BufferedImage[]{Scan.read(root,"layers/side/"+dir),under,Scan.read(temp,"0_0"),Scan.read(temp,a[3]+"_"+a[4])};
 for(int k=0;k<4;k++){
 for(int x=0;x<300;x+=12)for(int y=0;y<300;y+=12){g.setColor(new Color(((x+y)/12%2==0)?0x9be3ee:0x78c5d4));g.fillRect(k*300+x,u*300+y,12,12);}
 g.drawImage(imgs[k],k*300,u*300,k*300+300,u*300+300,a[1]-36,a[2]-36,a[1]+36,a[2]+36,null);
 }}
 g.dispose();ImageIO.write(out,"png",new File("control"+n+".png"));}}
}
