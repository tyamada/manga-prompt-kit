package fresh;
import java.nio.file.*;
import java.util.*;
import java.io.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
public class ChinEdge{
 static boolean skin(int c){return (c>>16&255)>230&&(c>>8&255)>185&&(c>>16&255)-(c&255)>16;}
 public static void main(String[] args)throws Exception{
  Path d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
  var centers=Files.readAllLines(d.resolve("../v1-turn-r32/face.csv"));try(var out=new PrintWriter(d.resolve("chin-edge.csv").toFile())){
   out.println("frame,offset,version,reversalL,reversalR,peakL,peakR,isolatedArea");
   for(int i=0;i<97;i++){
    BufferedImage a=ImageIO.read(d.resolve("ears/"+i+".png").toFile());
    for(int j=0;j<3;j++){
     int origin=440*j+220;int mid=(int)Math.round(3*Double.parseDouble(centers.get(i+1).split(",")[j==0?16:44]));
     int[] prior={-999,-999},peak={0,0},sum={0,0};int dots=0;
     for(int y=408;y<=447;y++){
      int l=0,r=-1,start=-200,last=-200,n=0;
      for(int x=mid-80;x<=mid+80;x++)if(skin(a.getRGB(origin+x,y-232))){
       if(x-last>3)start=x;
       last=x;n++;
       if(start<=mid+6&&x>=mid-6&&x-start>r-l){l=start;r=x;}
      }
      if(r-l<15)continue;
      for(int x=Math.max(l-12,mid-80);x<=Math.min(r+12,mid+80);x++)if((x<l||x>r)&&skin(a.getRGB(origin+x,y-232)))dots++;
      for(int k=0;k<2;k++){
       int edge=k==0?-l:r;
       if(prior[k]!=-999){int jump=Math.max(0,edge-prior[k]);sum[k]+=jump;peak[k]=Math.max(peak[k],jump);}
       prior[k]=edge;
      }
     }
     out.printf(Locale.ROOT,"%d,%s,%s,%.3f,%.3f,%.3f,%.3f,%.3f%n",i,rows.get(i+1).split(",")[3],new String[]{"art","32","33"}[j],sum[0]/3.,sum[1]/3.,peak[0]/3.,peak[1]/3.,dots/9.);
    }
   }
  }
 }
}
