package fresh;
import java.awt.image.BufferedImage;
import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;
public class Return {
 static BufferedImage load(String base,int t)throws Exception{return ImageIO.read(new File(base+t+".png"));}
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);
  try(var out=new PrintWriter(new File(args[0],"steps.csv"))){
   out.println("total,seconds,region,before,after");
   BufferedImage a=load("before",398),b=load("v",398);
   int[] yc={0,69,111,155,227};
   String[] names={"crown-fringe","brow-eyes","cheek-chin","neck-shoulders"};
   for(int t=399;t<=494;t++){
    BufferedImage c=load("before",t),d=load("v",t);
    for(int i=0;i<4;i++){
     int y=yc[i],h=yc[i+1]-y;
     out.printf("%d,%.3f,%s,%s,%s%n",t,(t-398)/30.,names[i],Audit.mae(a,c,-116,y,232,h),Audit.mae(b,d,-116,y,232,h));
    }
    a=c;b=d;
   }
  }
 }
}
