package fresh;
import javax.imageio.ImageIO;
import java.io.*;
class FullHeight {
 public static void main(String[] args)throws Exception{
 try(var log=new PrintWriter(new File(args[0],"full-height.csv"))){
 log.println("frame,y73,y74,alphaMaskDifference");
 for(int i=398;i<=494;i++){
 var p=ImageIO.read(new File(System.getProperty("prior"),"edit"+i+".png"));
 var q=ImageIO.read(new File("edit"+i+".png"));
 int a=1024,b=1024,n=0;
 for(int y=0;y<1024;y++)for(int x=0;x<512;x++){
 boolean l=(p.getRGB(x,y)>>>24)>120,r=(q.getRGB(x,y)>>>24)>120;
 if(l)a=Math.min(a,y);if(r)b=Math.min(b,y);if(l!=r)n++;}
 log.println((i-398)+","+a+","+b+","+n);
 }}}
}
