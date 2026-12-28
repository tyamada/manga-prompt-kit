import java.nio.file.*;
import java.io.*;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
class ViewBase62{
 public static void main(String[]args)throws Exception{
 var path=Path.of("../../artwork/N0278/hair-8views-v14");
 try(var out=new PrintWriter("audit/occlusion.csv")){
 out.println("view,lock,row,x,y,bareAlpha,stackAlpha,stackRGB");
 String view="";BufferedImage bare=null,stack=null;
 for(String s:Files.readAllLines(Path.of("audit/views.csv"))){
 if(!s.endsWith(",0"))continue;
 var a=s.split(",");
 if(!view.equals(a[0])){
 view=a[0];bare=ImageIO.read(path.resolve("bare/"+view+".png").toFile());stack=ImageIO.read(path.resolve("stack/"+view+".png").toFile());}
 int x=(int)Math.round(Double.parseDouble(a[3])),y=(int)Math.round(Double.parseDouble(a[4]));
 int p=stack.getRGB(x,y);
 out.println(view+","+a[1]+","+a[2]+","+x+","+y+","+(bare.getRGB(x,y)>>>24)+","+(p>>>24)+","+String.format("%06x",p&0xffffff));
 }}}}
