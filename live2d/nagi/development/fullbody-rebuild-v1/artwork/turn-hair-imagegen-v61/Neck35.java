import java.io.*;
import javax.imageio.ImageIO;
class Neck35 {
 public static void main(String[] args)throws Exception{
  try(PrintWriter out=new PrintWriter("neck-edge.csv")){
   out.println("frame,version,side,meanAbsErrorPx,maxStepPx,brightOverDark");
   for(String frame:new String[]{"f000","f096"}){
    var ref=ImageIO.read(new File("full/"+frame+".png"));
    for(int v:new int[]{60,61}){
     var p=ImageIO.read(new File("../turn-hair-imagegen-v"+v+"/composite/"+frame+".png"));
     for(int side:new int[]{0,1}){
      int last=0,step=0,err=0,pale=0;
      for(int y=433;y<=464;y++){
       int a=0,b=0;
       for(int i=0;i<36;i++){
        int x=side==0?328+i:462-i;
        int g=ref.getRGB(x,y)>>8&255,h=p.getRGB(x,y)>>8&255;
        if(a==i&&(ref.getRGB(x,y)>>16&255)<130)a=i+1;
        if(b==i&&(p.getRGB(x,y)>>16&255)<130)b=i+1;
        if(g<135&&h>=222)pale++;
       }
       if(y>433)step=Math.max(step,Math.abs(last-b));
       last=b;err+=Math.abs(b-a);
      }
      out.printf(java.util.Locale.US,"%s,%d,%s,%.2f,%d,%d%n",frame,v,side==0?"left":"right",err/32.,step,pale);
     }
    }
   }
  }
 }
}
