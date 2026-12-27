import javax.imageio.ImageIO;
import java.io.*;
import java.util.Locale;
class Fork36 {
 static int green(int c){return c>>8&255;}
 public static void main(String[] args)throws Exception{
  try(var out=new PrintWriter("fork.csv")){
   out.println("seconds,side,referenceSpace,v44Covered,v45Covered,newCovered,restored,guideMatch,guideDiff");
   for(int i=0;i<=32;i++){
    String path=String.format("/f%03d.png",3*i);
    var a=ImageIO.read(new File("full"+path));
    var b=ImageIO.read(new File("../turn-hair-imagegen-v44/layers/long"+path));
    var c=ImageIO.read(new File("layers/long"+path));
    for(int side=0;side<2;side++){
     int count=0,old=0,now=0,added=0,fixed=0,match=0;
     for(int y=752;y<=860;y++){
      int begin=-1;
      for(int x=side==0?222:462;x<=(side==0?324:556);x++){
       if(green(a.getRGB(x,y))>=135)continue;
       if(begin>=0&&x-begin<=42&&x-begin>=3){
        for(int u=begin+1;u<x;u++){
         if(green(a.getRGB(u,y))<150)continue;
         count++;
         boolean before=b.getRGB(u,y)>>>24!=0,after=c.getRGB(u,y)>>>24!=0;
         if(before)old++;if(after){now++;if(c.getRGB(u,y)==a.getRGB(u,y))match++;}
         if(!before&&after)added++;if(before&&!after)fixed++;
        }
       }
       begin=x;
      }
     }
     out.printf(Locale.US,"%.2f,%s,%d,%d,%d,%d,%d,%d,%d%n",i*.1,side==0?"left":"right",count,old,now,added,fixed,match,now-match);
    }
   }
  }
 }
}
