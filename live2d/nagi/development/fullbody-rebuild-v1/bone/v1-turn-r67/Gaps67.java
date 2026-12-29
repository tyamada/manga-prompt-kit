package fresh;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.io.*;
import static java.lang.Math.*;
class Gaps67 extends Natural{
 public static void main(String[] args)throws Exception{
 var path=Path.of(args[0]);
 try(var f=new PrintWriter("openings.csv")){
 f.println("k,x,y,clusterSize,nearestLight,nearestGap,clearBefore,clearAfter");
 for(String name:new String[]{"Natural","HalfNatural"}){
 for(String line:Files.readAllLines(path.resolve(name+".log"))){
 if(!line.startsWith("OPEN,")||!line.endsWith(",0"))continue;
 var r=line.split(",");int k=2*Integer.parseInt(r[1])+(name.startsWith("Half")?1:0),x=Integer.parseInt(r[2]),y=Integer.parseInt(r[3]);
 double light=100,gap=100;int[] area={0,0};
 for(int i=0;i<2;i++){
 var im=ImageIO.read(Path.of(args[1-i],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(66+i)+"_"+k/2+".png").toFile());
 var hair=mask(im);
 for(int u=x-24;u<=x+24;u++)for(int v=y-24;v<=y+24;v++)if(clear(im.getRGB(u,v))){
 double d=hypot(u-x,v-y);if(d<16)area[i]++;
 if(i==1){light=min(light,d);if(flags(hair,v*W+u)!=0)gap=min(gap,d);}}}
 f.printf(java.util.Locale.ROOT,"%d,%d,%d,%s,%.2f,%.2f,%d,%d%n",k,x,y,r[4],light,gap,area[0],area[1]);
 }}}}}
