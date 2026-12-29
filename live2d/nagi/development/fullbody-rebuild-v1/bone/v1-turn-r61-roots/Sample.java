import javax.imageio.ImageIO;
import java.awt.image.*;
import java.io.*;
import java.util.*;
class Sample{
 static File dir=new File("../../artwork/N0278/hair-8views-v14");
 static BufferedImage read(String name)throws Exception{return ImageIO.read(new File(dir,name+".png"));}
 public static void main(String[] args)throws Exception{
 try(var o=new PrintWriter("profiles.csv");var m=new PrintWriter("layers.csv")){
 o.println("view,x,y,r,g,b,bangs,side,back");
 for(String view:"front right45 right90 right135 back left135 left90 left45".split(" ")){
 var im=read("stack/"+view);var a=read("layers/bangs/"+view);var b=read("layers/side/"+view);var c=read("layers/back/"+view);
 for(int y=48;y<=175;y++)for(int x=235;x<=405;x++){
 int v=im.getRGB(x,y);if((v>>>24)<128)continue;
 o.println(view+","+x+","+y+","+(v>>16&255)+","+(v>>8&255)+","+(v&255)+","+(a.getRGB(x,y)>>>24)+","+(b.getRGB(x,y)>>>24)+","+(c.getRGB(x,y)>>>24));
 }}
 m.println("sec,source,layer,half,firstY,firstX");
 for(int k=0;k<=32;k++)for(String group:new String[]{"short","long"}){
 var im=ImageIO.read(new File(String.format("../../artwork/turn-hair-imagegen-v61/layers/%s/f%03d.png",group,3*k)));
 for(int side=0;side<2;side++){
 outer:for(int y=0;y<640;y++){
 int n=0,s=0;for(int x=side*390;x<(side+1)*390;x++)if((im.getRGB(x,y)>>>24)>=128){n++;s+=x;}
 if(n>=4){m.println(k/10.+",art,"+group+","+side+","+(y+47)+","+Math.round(1.*s/n));break outer;}}}
 }
 }}}
