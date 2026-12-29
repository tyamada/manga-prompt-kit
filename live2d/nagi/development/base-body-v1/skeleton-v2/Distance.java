import java.io.*;
import javax.imageio.*;
class Distance{
 public static void main(String[] args)throws Exception{
 try(var out=new BufferedOutputStream(new FileOutputStream(args[0]))){
 for(String n:"front right45 right90 right135 back left135 left90 left45".split(" ")){
 var im=ImageIO.read(new File(n.equals("front")?"../front-v1/idle.png":"art/"+n+".png"));
 for(int base:new int[]{780,1400}){
 int[] d=new int[992*200];
 for(int i=0;i<d.length;i++)d[i]=i/992+base<1586&&im.getRGB(i%992,i/992+base)<0?0:100;
 for(int i=993;i<d.length-993;i++)d[i]=Math.min(d[i],1+Math.min(d[i-1],d[i-992]));
 for(int i=d.length-994;i>=993;i--)d[i]=Math.min(d[i],1+Math.min(d[i+1],d[i+992]));
 for(int a:d)out.write(a);
 }
 }}}
}
