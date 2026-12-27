package testhair;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
class Board {
 public static void main(String[] args)throws Exception{
 int[][] crops={{5,279,213,2,-4},{7,243,270,0,-3},{2,350,233,1,3},{2,378,307,0,2},{3,393,348,0,4},{6,303,168,1,-4},{0,357,169,2,4},{1,401,343,0,4},{7,329,310,0,4}};
 for(int n=0;n<3;n++){
 var out=new BufferedImage(1200,900,1);var g=out.createGraphics();
 for(int u=0;u<3;u++){
 var a=crops[n*3+u];var dir=Motion.dirs[a[0]];var temp=new File(System.getProperty("tempDir"),dir);
 var root=new File("../hair-8views-v13");
 var imgs=new BufferedImage[]{Scan.read(root,"bare/"+dir),Scan.read(temp,"0_0"),Scan.read(temp,a[3]+"_"+a[4]),Scan.read(temp,a[3]+"_"+(-a[4]))};
 for(int k=0;k<4;k++){
 for(int x=0;x<300;x+=12)for(int y=0;y<300;y+=12){g.setColor(new Color(((x+y)/12%2==0)?0x9be3ee:0x78c5d4));g.fillRect(k*300+x,u*300+y,12,12);}
 g.drawImage(imgs[k],k*300,u*300,k*300+300,u*300+300,a[1]-36,a[2]-36,a[1]+36,a[2]+36,null);
 }}
 g.dispose();ImageIO.write(out,"png",new File("board"+n+".png"));}}
}
