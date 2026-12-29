package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Measure extends Audit{
 static int[] read(File f)throws Exception{return ImageIO.read(f).getRGB(0,0,W,H,null,0,W);}
 static int z(int x,int y){
 if(y<147)return x<390?0:1;
 if(y<403&&abs(x-390)>95)return x<390?2:3;
 if(y>=403&&abs(x-390)>130)return x<390?4:5;
 return 6;}
 static double loss(int a,int b){
 int aa=a>>>24,bb=b>>>24;
 return (hair(a)!=hair(b)?1:0)+abs(aa-bb)/320.+min(aa,bb)/255.*min(1,abs((a>>8&255)-(b>>8&255))/64.);
 }
}
