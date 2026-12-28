package fresh;
import java.awt.*;import java.awt.image.*;import javax.imageio.*;import java.io.*;import java.nio.file.*;import static java.lang.Math.*;
class Study extends Check46{
 static BufferedImage read(File f)throws Exception{return ImageIO.read(f);}
 static BufferedImage frame(int rev,int k)throws Exception{
 return read(k%2==0?new File(rev==47?System.getProperty("prior"):".","ZoomHair"+(398+k/2)+".png"):new File(rev==47?System.getProperty("prior"):".","mid"+rev+"_"+(k/2)+".png"));}
 static int line(BufferedImage a,int x){
 double best=65;int at=0;
 for(int y=399;y<=450;y++){
 int c=a.getRGB(x,y-6);if(!light(c)||!flesh(a.getRGB(x,y+6)))continue;
 double v=l(c)-l(a.getRGB(x,y));if(v>best){best=v;at=y;}
 }return at;}
 static double dip(BufferedImage a,int x,int y){double v=255;for(int i=-1;i<=1;i++)v=min(v,l(a.getRGB(x,y+i)));return v;}
 static int top(BufferedImage a){for(int y=0;y<200;y++)for(int x=0;x<W;x++)if((a.getRGB(x,y)>>>24)>120)return y;return -1;}
}
