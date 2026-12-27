package testhair;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
class Compare {
 public static void main(String[] args)throws Exception{
 int[][] crops={{7,262,181,2,-4},{7,262,181,1,-4},{1,401,347,0,2},{3,387,257,2,4},{5,279,213,2,-4},{6,303,168,2,-4},{0,358,165,2,4},{3,393,348,0,4}};
 try(var log=new PrintWriter("regions.csv")){
 log.println("view,x,y,mode,value,version,sidePixels,duplicateDark,changedAlphaHoles,newSkin");
 for(int n=0;n<2;n++){
 var out=new BufferedImage(1152,1152,1);var g=out.createGraphics();
 for(int u=0;u<4;u++){
 var a=crops[n*4+u];var dir=Motion.dirs[a[0]];
 for(int v=3;v<5;v++){
 var temp=new File(System.getProperty("tempDir")+v,dir);
 var root=new File("../hair-8views-v1"+v);
 var side=Scan.read(root,"layers/side/"+dir);var base=Scan.read(root,"bare/"+dir);
 var lower=Scan.read(root,"layers/"+(a[0]==3||a[0]==5?"bangs":"back")+"/"+dir);
 var idle=Scan.read(temp,"0_0");var img=Scan.read(temp,a[3]+"_"+a[4]);
 int count=0,dup=0,holes=0,gain=0;
 for(int y=a[2]-36;y<a[2]+36;y++)for(int x=a[1]-36;x<a[1]+36;x++){
 int s=side.getRGB(x,y),f=lower.getRGB(x,y);
 if((s>>>24)>100)count++;
 if(Scan.dark(s)&&Scan.dark(f))dup++;
 if((idle.getRGB(x,y)>>>24)>=150&&(img.getRGB(x,y)>>>24)<100)holes++;
 if(Scan.skin(img.getRGB(x,y))&&!Scan.skin(idle.getRGB(x,y)))gain++;}
 log.println(dir+","+a[1]+","+a[2]+","+Scan.modes[a[3]]+","+a[4]+","+(10+v)+","+count+","+dup+","+holes+","+gain);
 for(int k=0;k<2;k++){
 int left=(v-3+2*k)*288,top=u*288;
 for(int x=0;x<288;x+=12)for(int y=0;y<288;y+=12){g.setColor(new Color(((x+y)/12%2==0)?0x9be3ee:0x78c5d4));g.fillRect(left+x,top+y,12,12);}
 g.drawImage(k==0?side:img,left,top,left+288,top+288,a[1]-36,a[2]-36,a[1]+36,a[2]+36,null);
 }}}
 g.dispose();ImageIO.write(out,"png",new File("compare"+n+".png"));}}}
}
