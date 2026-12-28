package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Openings extends Natural{
 public static void main(String[]args)throws Exception{
 boolean test=args.length>3;
 try(var f=new PrintWriter(test?"test-gaps.csv":"prior-openings.csv")){
 f.println("k,x,y,version,brightPixels,closestGap,clearAtSeed");
 int[][] seeds={{1,322,246},{1,374,273},{1,317,285},{1,480,306},{1,502,355},{55,274,274},{191,316,286}};
 for(int[] s:seeds){
 int k=s[0],x=s[1],y=s[2];
 for(int v=0;v<(test?11:3);v++){
 if(test&&v>=2&&k==55)continue;
 var path=v>=2&&test?Path.of(args[2],"p"+(v-2)+"_"+k+".png"):Path.of(args[v],"mid"+(73+v)+"_"+k/2+".png");
 var im=ImageIO.read(path.toFile());var hair=mask(im);int n=0;double nearest=100;
 for(int j=y-16;j<=y+16;j++)for(int i=x-16;i<=x+16;i++){
 double d=Math.hypot(i-x,j-y);if(d>16||!clear(im.getRGB(i,j)))continue;
 n++;if(flags(hair,j*W+i)>0)nearest=Math.min(nearest,d);}
 f.printf(java.util.Locale.ROOT,"%d,%d,%d,%d,%d,%.2f,%b%n",k,x,y,v>=2&&test?v-2:v+73,n,nearest,clear(im.getRGB(x,y)));
 }}}}}
