import javax.imageio.*;
import java.io.*;
import java.util.*;
import java.nio.file.*;
class Sample{
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("projection.csv"));
 try(var out=new PrintWriter("seams.csv")){
 out.println("view,point,x,seam_y,projected_y,delta_px");
 String last="";java.awt.image.BufferedImage im=null;
 for(var line:rows){
 var r=line.split(",");if(!r[1].matches("(Knee|Ankle)\\..")||r[5].isEmpty())continue;
 String n=r[0];if(!last.equals(n)){
 im=ImageIO.read(new File(n.equals("front")?"../front-v1/idle.png":"../idle-v1/"+n+".png"));last=n;}
 int x=Integer.parseInt(r[5]),y=Integer.parseInt(r[6]);int[] edge=new int[11];
 for(int k=-5;k<=5;k++){
 int best=-999;
 for(int b=y-32;b<=y+32;b++){
 int score=0;
 for(int q=2;q<=6;q++)score+=((im.getRGB(x+k,b+q)>>16)&255)-((im.getRGB(x+k,b-q)>>16)&255);
 if(score>best){edge[k+5]=b;best=score;}
 }}
 Arrays.sort(edge);out.printf(Locale.ROOT,"%s,%s,%d,%d,%s,%.2f%n",n,r[1],x,edge[5],r[4],Double.parseDouble(r[4])-edge[5]);
 }}}
}
