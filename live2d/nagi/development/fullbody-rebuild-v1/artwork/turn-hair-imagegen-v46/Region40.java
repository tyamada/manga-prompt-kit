import java.io.*;
import java.util.Locale;
import javax.imageio.ImageIO;
// Mean absolute RGB error and error in the signed RGB change per channel.
class Region40 {
 static int[] pixels(String path)throws Exception{
  var im=ImageIO.read(new File(path));
  return im.getRGB(0,0,im.getWidth(),im.getHeight(),null,0,im.getWidth());
 }
 public static void main(String[] args)throws Exception{
  String[] names={"leftSleeve","rightSleeve","jawNeck","leftEye","rightEye","rightFold","ear","underChin"};
  int[][] boxes={{110,592,220,933},{560,592,670,933},{400,370,522,469},{255,252,390,322},{427,252,521,322},{460,729,543,842},{450,267,534,420},{284,404,499,546}};
  try(var out=new PrintWriter("regions.csv")){
   out.println("time,region,v45_rgb,v46_rgb,v45_transition,v46_transition");
   int[][] prior=null;
   for(int i=0;i<=32;i++){
    String f=String.format("/f%03d.png",i*3);
    int[][] imgs={pixels("full"+f),pixels("../turn-hair-imagegen-v45/composite"+f),pixels("composite"+f)};
    if(imgs[0].length!=780*933)throw new AssertionError(imgs[0].length);
    for(int k=0;k<boxes.length;k++){
     int[] b=boxes[k];double[] sum=new double[4];
     for(int y=b[1];y<b[3];y++)for(int x=b[0];x<b[2];x++){
      int j=y*780+x;
      for(int v=1;v<=2;v++)for(int bit=0;bit<=16;bit+=8){
       int d=((imgs[v][j]>>bit)&255)-((imgs[0][j]>>bit)&255);
       sum[v-1]+=Math.abs(d);
       if(i>0)sum[v+1]+=Math.abs(d-(((prior[v][j]>>bit)&255)-((prior[0][j]>>bit)&255)));
      }
     }
     out.printf(Locale.US,"%.2f,%s",i*.1,names[k]);
     for(int m=0;m<4;m++)if(m>=2&&i==0)out.print(",");else out.printf(Locale.US,",%.4f",sum[m]/(3*(b[2]-b[0])*(b[3]-b[1])));
     out.println();
    }
    prior=imgs;
   }
  }
 }
}
