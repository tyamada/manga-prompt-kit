import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;
class Curve{
 public static void main(String[] args)throws Exception{
 Locale.setDefault(Locale.US);
 try(var out=new PrintWriter("curves.csv")){
 out.println("frame,side,v27mean,v28mean,v27large,v28large");
 for(int t=0;t<=96;t+=3){
 double[][] bend=new double[2][2];int[][] jumps=new int[2][2];
 for(int v=0;v<2;v++){
 var p=ImageIO.read(new File(String.format((v==0?"../turn-hair-imagegen-v27/":"")+"layers/long/f%03d.png",t)));
 for(int s=0;s<2;s++){
 int[] x=new int[570];
 for(int y=290;y<560;y++)for(int z=0;z<240;z++)if((p.getRGB(394+(s*2-1)*z,y)>>>24)>127)x[y]=z;
 int count=0;
 for(int y=306;y<523;y++){
 if(x[y-5]*x[y]*x[y+5]==0)continue;
 int b=Math.abs(x[y+5]+x[y-5]-2*x[y]);
 bend[s][v]+=b;if(b>=5)jumps[s][v]++;count++;
 }
 bend[s][v]/=count;
 }}
 for(int s=0;s<2;s++)out.printf("%d,%s,%.3f,%.3f,%d,%d%n",t,s==0?"L":"R",bend[s][0],bend[s][1],jumps[s][0],jumps[s][1]);
 }}}
}
