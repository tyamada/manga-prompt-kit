import java.nio.file.*;import javax.imageio.*;import java.io.*;
class Verify{
 public static void main(String[]args)throws Exception{
 int misses=0,files=0;String last="";java.awt.image.BufferedImage image=null;
 for(var l:Files.readAllLines(Path.of("projection.csv")).subList(1,57513)){
 var r=l.split(",");String path="art/"+r[0]+"-"+r[1]+".png";
 if(!last.equals(path)){
 image=ImageIO.read(new File(path));last=path;files++;
 for(int y=0;y<1586;y++)if((image.getRGB(0,y)|image.getRGB(1183,y))!=0)throw new Error(path);
 }
 int x=(int)Math.round(Double.parseDouble(r[3])),y=(int)Math.round(Double.parseDouble(r[4]));
 if(image.getRGB(x,y)==0){
 misses++;boolean ok=false;
 for(int i=-1;i<=1;i++)for(int k=-1;k<=1;k++)ok|=image.getRGB(x+i,y+k)!=0;
 if(!ok||!r[2].equals("Crown"))throw new Error(path);
 }
 }
 System.out.println(files+" images; within one pixel: "+misses);
 }}
