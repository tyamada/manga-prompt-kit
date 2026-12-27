package fresh;
import java.util.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Separation{
 static boolean open(int c){return (c>>>24)<128||((c>>16)&255)>196&&((c>>8)&255)>198&&(c&255)>205;}
 public static void main(String[] args)throws Exception{
 Path d=Path.of(args[0]);var frames=Files.readAllLines(d.resolve("frames.csv"));
 try(var out=new PrintWriter(d.resolve("separation.csv").toFile());var detail=new PrintWriter(d.resolve("slot.csv").toFile())){
 out.println("frame,offset,version,side,rows,area,maxWidth,meanLockWidth,firstY,lastY");
 detail.println("frame,version,side,y,inner,outer,tip");
 for(int i=0;i<97;i++){
 String[] f=frames.get(i+1).split(",");
 for(int j=0;j<(new File("ZoomHair494.png").exists()?3:2);j++){
 var im=ImageIO.read(j==0?d.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile():new File((j==1?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
 for(int side:new int[]{-1,1}){
 int n=0,area=0,max=0,sum=0,first=0,last=0;
 String p=i+","+new String[]{"art","31","32"}[j]+","+(side<0?"L":"R");
 for(int y=70;y<=125;y++){
 int x=255;while(x>165&&open(im.getRGB(390+x*side,y*3)))x--;
 int tip=x;while(x>165&&!open(im.getRGB(390+x*side,y*3)))x--;
 int outer=x;while(x>156&&open(im.getRGB(390+x*side,y*3)))x--;
 if(outer-x<3||tip-outer<2||tip-outer>30||x<=156)continue;
 if(n==0)first=y;last=y;n++;area+=outer-x;max=Math.max(max,outer-x);sum+=tip-outer;
 detail.printf(Locale.ROOT,"%s,%d,%.2f,%.2f,%.2f%n",p,y,x/3.,outer/3.,tip/3.);
 }
 out.printf(Locale.ROOT,"%d,%s,%s,%s,%d,%.2f,%.2f,%.2f,%d,%d%n",i,f[3],new String[]{"art","31","32"}[j],side<0?"L":"R",n,area/3.,max/3.,sum/(3.*Math.max(1,n)),first,last);
 }
 }
 }
 }
 }
}
