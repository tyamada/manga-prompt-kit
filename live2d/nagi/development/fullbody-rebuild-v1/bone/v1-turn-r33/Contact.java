package fresh;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
public class Contact{
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static int find(BufferedImage m,int sign,int center,int y){
  // The ear-facing edge of the principal lock. Small isolated ink marks are excluded.
  int end=-1,best=100;
  for(int x=Math.max(0,center-15);x<center+55;x++){
   if(!hair(m.getRGB(390+sign*x,y)))continue;
   int a=x;
   while(x<center+55&&hair(m.getRGB(390+sign*x,y)))x++;
   if(x-a<6||x>=center+55)continue;
   int cost=Math.abs(x-(center+31))+Math.max(0,12-(x-a));
   if(cost<best){best=cost;end=x;}
  }
  return end;
 }
 public static void main(String[] args)throws Exception{
  Path d=Path.of(args[0]);var frames=Files.readAllLines(d.resolve("frames.csv"));
  try(var out=new PrintWriter(d.resolve("contact.csv").toFile())){
   out.println("frame,time,offset,side,rows,edgeError32,edgeError33");
   for(String line:Files.readAllLines(d.resolve("../v1-turn-r32/all.csv"))){
    String[] r=line.split(",",-1);if(!r[4].startsWith("short"))continue;
    int i=Integer.parseInt(r[0]),s=r[4].endsWith("L")?-1:1;
    int c=(int)Math.round(3*Math.abs(Double.parseDouble(r[6].isEmpty()?r[13]:r[6])));
    var art=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile());
    var old=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png"));
    var now=ImageIO.read(new File("ZoomHair"+(398+i)+".png"));
    int count=0,b=0,n=0;
    for(int y=276;y<357;y++){
     int x=find(art,s,c,y),p=find(old,s,c,y),q=find(now,s,c,y);
     if(x<0||p<0||q<0)continue;
     b+=Math.abs(p-x);n+=Math.abs(q-x);count++;
    }
    out.printf(Locale.ROOT,"%d,%s,%s,%s,%d,%s,%s%n",i,r[1],r[3],s<0?"L":"R",count,avg(b,count),avg(n,count));
   }
  }
 }
 static String avg(int n,int k){return k<12?"":String.format(Locale.ROOT,"%.3f",n/(3.*k));}
}
