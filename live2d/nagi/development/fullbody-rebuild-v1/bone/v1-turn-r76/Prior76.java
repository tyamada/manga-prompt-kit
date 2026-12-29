package fresh;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.io.*;
import static java.lang.Math.*;
class Prior76 extends Natural{
 public static void main(String[] args)throws Exception{
 var path=Path.of(args[0]);
 try(var f=new PrintWriter("tracked.csv")){
 f.println("k,x,y,clusterSize,nearestLight,nearestGap,clearBefore,clearAfter");
 for(String line:Files.readAllLines(Path.of("../v1-turn-r75/gap-shifts.csv"))){
 if(line.startsWith("k,"))continue;
 var r=line.split(",");int k=Integer.parseInt(r[0]),x=Integer.parseInt(r[1]),y=Integer.parseInt(r[2]); double light=100,gap=100;int[] area={0,0};
 for(int i=0;i<2;i++){
 var im=ImageIO.read(Path.of(args[1-i],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(75+i)+"_"+k/2+".png").toFile());
 var hair=mask(im);
 for(int u=x-24;u<=x+24;u++)for(int v=y-24;v<=y+24;v++)if(clear(im.getRGB(u,v))){
 double d=hypot(u-x,v-y);if(d<16)area[i]++;
 if(i==1){light=min(light,d);if(flags(hair,v*W+u)!=0)gap=min(gap,d);}}}
 f.printf(java.util.Locale.ROOT,"%d,%d,%d,%s,%.2f,%.2f,%d,%d%n",k,x,y,r[3],light,gap,area[0],area[1]);
 }}}}
