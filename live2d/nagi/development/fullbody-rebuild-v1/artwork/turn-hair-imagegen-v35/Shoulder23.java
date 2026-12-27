import java.io.File;
import javax.imageio.ImageIO;
class Shoulder23 {
 public static void main(String[] args)throws Exception {
  System.out.println("version,time,side,shoulderRowsWithoutInk,sleeveRowsWithoutInk,isolatedInk");
  for(int v:new int[]{34,35})for(int f:new int[]{15,66}){
   var im=ImageIO.read(new File(String.format("../turn-hair-imagegen-v%d/bare/f%03d.png",v,f)));
   for(int side=0;side<2;side++){
    int a=0,b=0,c=0;
    for(int y=535;y<910;y++){
     int count=0;
     for(int d=55;d<(y<615?230:145);d++){
      int x=side==0?d:im.getWidth()-1-d;
      if((im.getRGB(x,y)>>8&255)>=160)continue;
      count++;
      int near=0;
      for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
       if((im.getRGB(x+i,y+j)>>8&255)<160)near++;
      if(near<=2)c++;
     }
     if(count==0){if(y<615)a++;else b++;}
    }
    System.out.printf("%d,%.2f,%s,%d,%d,%d%n",v,f/30.,side==0?"left":"right",a,b,c);
   }
  }
 }
}
