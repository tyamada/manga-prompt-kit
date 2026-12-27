package fresh;
import java.nio.file.*;
import java.io.*;
import javax.imageio.*;
import java.util.*;
public class Span extends Hair {
 public static void main(String[] args)throws Exception{
  Path dir=Path.of(args[0]);s=3718./1240;cx=390;top=3*(975-930*3718./3720)-137;
  try(var log=new PrintWriter(dir.resolve("span.csv").toFile())){
   log.println("revision,frame,side,edge,width,expandedWidth,rows");
   for(int v:new int[]{16,17}){
    var rows=Files.readAllLines(dir.resolve("hair"+v+".csv"));
    for(int i=0;i<97;i++){
     b=ImageIO.read(new File((v==16?"ZoomOld":"Zoom")+"Hair"+(398+i)+".png"));
     for(int q=1;q<=2;q++){
      String[] f=rows.get(1+17*i+q).split(",",-1);
      int direction=q==1?-1:1;
      var widths=new ArrayList<Double>();
      if(!f[3].isEmpty()){
       int start=(int)Math.round(cx+s*Double.parseDouble(f[3]))+(direction<0?-1:0);
       for(int y=py(105)-7;y<=py(105)+7;y++){
        int a=start;
        if(!hair(color(a,y)))for(int m=1;m<=4;m++)if(hair(color(start+direction*m,y))){a=start+direction*m;break;}
        if(!hair(color(a,y)))continue;
        int p=a;
        while(Math.abs(a-p)<7&&hair(color(p-direction,y)))p-=direction;
        int z=p;while(Math.abs(z-p)<90&&hair(color(z,y)))z+=direction;
        if(Math.abs(z-p)<90&&Math.abs(z-p)>=6)widths.add(Math.abs(z-p)/s);
       }
      }
      log.println(v+","+i+","+f[1]+","+f[3]+","+f[5]+","+(widths.size()>=8?String.format(Locale.ROOT,"%.3f",med(widths)):"")+","+widths.size());
     }
    }
   }
  }
 }
}
