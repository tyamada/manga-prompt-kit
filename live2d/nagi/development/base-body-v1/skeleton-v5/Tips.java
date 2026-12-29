import javax.imageio.*;
import java.io.*;
import java.nio.file.*;
class Tips{
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter("tips.csv")){
 out.println("version,view,joint,x,y,skin_in_3x3");
 for(var dir:new String[]{"../skeleton-v4/",""})for(var name:new String[]{"right135","left135","left45"}){
 var im=ImageIO.read(new File(dir+"art/"+name+".png"));
 for(var row:Files.readAllLines(Path.of(dir+"projection.csv"))){
 var r=row.split(",");
 if(!name.equals(r[0])||!r[1].matches("(Index|Middle|Ring|Little|Thumb)Tip[.][RL]"))continue;
 int x=(int)Math.round(Double.parseDouble(r[3])),y=(int)Math.round(Double.parseDouble(r[4])),skin=0;
 for(int u=x-1;u<=x+1;u++)for(int v=y-1;v<=y+1;v++){
 int c=im.getRGB(u,v);
 if(c<0&&((c>>16)&255)>(c&255)+15)skin++;}
 out.println((dir.isEmpty()?"v5":"v4")+","+name+","+r[1]+","+x+","+y+","+skin);
 }}}}}
