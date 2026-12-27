package fresh;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Rim{
 static boolean skin(int c){return (c>>16&255)>154&&(c>>16&255)-(c&255)>14;}
 static double med(List<Integer> a){Collections.sort(a);return a.get(a.size()/2)/3.;}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]);var rows=Files.readAllLines(root.resolve("frames.csv"));
  try(var out=new PrintWriter(root.resolve("ear-rim.csv").toFile())){
   out.println("frame,offset,version,side,edgeX,centerY,width,height,ink,inkStep,edgeStep");
   double[][] prev=new double[6][];
   for(int i=0;i<97;i++){
    var a=ImageIO.read(root.resolve("ears/"+i+".png").toFile());
    for(int j=0;j<3;j++)for(int s=0;s<2;s++){
     int sign=s==0?-1:1,cx=440*j+220;
     List<Integer> edge=new ArrayList<>(),width=new ArrayList<>(),ink=new ArrayList<>(),ys=new ArrayList<>();
     for(int y=39;y<133;y++){
      int start=-1,end=-1;
      for(int x=193;x>=78;x--){
       if(skin(a.getRGB(cx+sign*x,y))){
        if(start<0)start=x;end=x;
       }else if(end>=0&&end-x>3)break;
      }
      if(start<110||start-end<6)continue;
      int line=0;
      for(int x=start+1;x<=start+10;x++){
       int c=a.getRGB(cx+sign*x,y);
       if((c>>16&255)>127)break;
       line++;
      }
      ys.add(y);edge.add(sign*start);width.add(start-end+1);ink.add(line);
     }
     int key=j*2+s;
     out.print(i+","+rows.get(i+1).split(",")[3]+","+new String[]{"art","28","29"}[j]+","+(s==0?"L":"R"));
     if(ys.size()<12){prev[key]=null;out.println(",,,,,,,");continue;}
     double e=med(edge),k=med(ink);
     out.printf(Locale.ROOT,",%.3f,%.3f,%.3f,%.3f,%.3f",e,med(ys)+232./3,med(width),(ys.get(ys.size()-1)-ys.get(0)+1)/3.,k);
     if(prev[key]==null)out.print(",,");else out.printf(Locale.ROOT,",%.3f,%.3f",k-prev[key][1],e-prev[key][0]);
     out.println();prev[key]=new double[]{e,k};
    }
   }
  }
 }
}
