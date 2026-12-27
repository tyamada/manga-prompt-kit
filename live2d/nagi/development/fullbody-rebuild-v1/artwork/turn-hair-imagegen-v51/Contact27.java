import javax.imageio.ImageIO;
import java.io.File;
class Contact27 {
 public static void main(String[] args)throws Exception{
  System.out.println("frame,changes,xMin,xMax,yMin,yMax,removed,removedDark,brightCovered");
  for(int f:new int[]{36,39,51,69,75,84}){
   String name=String.format("/f%03d.png",f);
   var ref=ImageIO.read(new File("full"+name));
   var before=ImageIO.read(new File("../turn-hair-imagegen-v50/layers/long"+name));
   var after=ImageIO.read(new File("layers/long"+name));
   var composite=ImageIO.read(new File("composite"+name));
   int count=0,x0=999,x1=0,y0=999,y1=0,removed=0,dark=0,covered=0;
   for(int y=0;y<ref.getHeight();y++)for(int x=0;x<ref.getWidth();x++){
    int p=before.getRGB(x,y),q=after.getRGB(x,y);
    if(p==q)continue;
    count++;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);
    int g=ref.getRGB(x,y)>>8&255;
    if((q>>>24)==0){removed++;if(g<150)dark++;}
    else if(g>=229)covered++;
    if((f!=69&&f!=75)||!Stack.in51(f/3,x,y)||q!=0||composite.getRGB(x,y)!=ref.getRGB(x,y))throw new AssertionError("unexpected long hair change "+f+" "+x+","+y);
   }
   if(count==0)x0=x1=y0=y1=-1;
   System.out.printf("%d,%d,%d,%d,%d,%d,%d,%d,%d%n",f,count,x0,x1,y0,y1,removed,dark,covered);
  }
 }
}
