package fresh;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;
public class Detail{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);
 try(var out=new PrintWriter(dir.resolve("detail.csv").toFile());var js=new PrintWriter(dir.resolve("masks.js").toFile())){
 out.println("frame,side,artHairMissingPx2,sleeveGapPx2,artBrightPx2,modelBrightPx2,brightBothPx2");
 js.println("const masks={");
 for(var row:Files.readAllLines(dir.resolve("../v1-turn-r29/frames.csv"))){
 if(!row.endsWith(",0"))continue;
 int t=Integer.parseInt(row.split(",")[0]),i=t-398;
 var mask=ImageIO.read(dir.resolve("mask/"+i+".png").toFile()).getRaster();
 var src=ImageIO.read(new File("art"+t+".png"));var img=ImageIO.read(new File("ZoomHair"+t+".png"));
 js.print(i+":[");
 for(int y=0;y<1260;y++)for(int x=0;x<960;x++){
 int k=mask.getSample(x,y,0);if(k==0)continue;int e=x;
 while(e<959&&mask.getSample(e+1,y,0)==k)e++;
 js.print((960*y+x)+","+(e-x+1)+","+k+",");x=e;
 }
 js.println("],");
 for(int s:new int[]{-1,1}){
 int missing=0,gap=0,ah=0,mh=0,both=0;
 for(int y=0;y<1260;y++)for(int u=0;u<480;u++){
 int x=480+s*u,a=src.getRGB(x,y),b=img.getRGB(x,y);
 boolean hair=Measure.hair(a);int k=mask.getSample(x,y,0)&63;
 if(y<480&&u<240&&hair&&k==0)missing++;
 if(y>=750&&y<1140&&u>235&&u<375&&hair&&(b>>>24)<128){
 boolean left=false,right=false;
 for(int z=1;z<=36;z++){
 if((img.getRGB(x-z,y)>>>24)>=128)left=true;
 if((img.getRGB(x+z,y)>>>24)>=128)right=true;
 }
 if(left&&right)gap++;
 }
 if(y>=54&&y<249&&u<245){
 boolean A=hair&&Measure.Y(a)>90,B=k>0&&Measure.hair(b)&&Measure.Y(b)>90;
 if(A)ah++;if(B)mh++;if(A&&B)both++;
 }
 }
 out.printf(Locale.ROOT,"%d,%s,%.2f,%.2f,%.2f,%.2f,%.2f%n",i,s<0?"L":"R",missing/9.,gap/9.,ah/9.,mh/9.,both/9.);
 }
 }
 js.println("}");
 }
 }
}
