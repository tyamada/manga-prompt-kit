package fresh;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
public class Neck {
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]);Files.createDirectories(root.resolve("neck"));
  var rows=Files.readAllLines(root.resolve("frames.csv"));
  double[][] prev=new double[3][4];
  try(var csv=new PrintWriter(root.resolve("neck.csv").toFile())){
   csv.println("frame,offset,version,left,right,width,shadowArea,dLeft,dRight,dWidth,dShadowArea,transparent,centerSpan,spanY");
   for(int i=0;i<97;i++){
    var f=rows.get(i+1).split(",");
    var panel=new BufferedImage(900,225,1);
    var g=panel.createGraphics();
    for(int j=0;j<3;j++){
     var im=ImageIO.read(j==0?root.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile():new File((j==1?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
     g.drawImage(im,j*300,0,j*300+300,225,240,360,540,585,null);
     int l=0,r=0,n=0,shadow=0,holes=0,span=0,row=0;
     for(int y=435;y<=492;y++){
      int a=480,b=300,run=0;
      for(int x=300;x<480;x++){
       int c=im.getRGB(x,y),red=c>>16&255,green=c>>8&255,blue=c&255;
       if((c>>>24)<128){holes++;run++;if(run>span&&x>=390&&x-run<390){span=run;row=y;}continue;}run=0;
       if(red>155&&green>90&&red-blue>26&&red-green>14){
        a=Math.min(a,x);b=Math.max(b,x);if(red<231)shadow++;
       }
      }
      if(y>=450&&y<=465&&b>a){l+=a-390;r+=b-390;n++;}
     }
     if(n==0)throw new IOException("frame "+i);
     double[] v={l/(3.*n),r/(3.*n),(r-l+n)/(3.*n),shadow/9.};
     csv.print(i+","+f[3]+","+new String[]{"art","29","30"}[j]);
     for(double x:v)csv.printf(Locale.ROOT,",%.3f",x);
     for(int k=0;k<4;k++)csv.printf(Locale.ROOT,",%.3f",i==0?0:v[k]-prev[j][k]);
     csv.println(","+holes+","+span+","+row);prev[j]=v;
    }
    g.dispose();ImageIO.write(panel,"png",root.resolve("neck/"+i+".png").toFile());
   }
  }
 }
}
