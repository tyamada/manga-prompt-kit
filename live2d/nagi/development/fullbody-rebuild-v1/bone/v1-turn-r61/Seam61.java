import java.io.*;
import javax.imageio.ImageIO;
class Seam61 {
 static int[] read(File d,String file,int k)throws Exception{
 return ImageIO.read(new File(d,file+k+".png")).getRGB(0,0,780,800,null,0,780);
 }
 static int alpha(int[] im,int i){return im[i]>>>24;}
 static double[] metric(int[] im,int top,int bottom){
 double rough=0,valley=0;
 for(int y=top;y<=bottom;y++)for(int x=120;x<660;x++){
 int i=y*780+x,a=alpha(im,i);
 int local=4*a-alpha(im,i-1)-alpha(im,i+1)-alpha(im,i-780)-alpha(im,i+780);
 rough+=local*local/65025.;
 int v=0;
 for(int step:new int[]{1,779,780,781})
 v=Math.max(v,Math.min(alpha(im,i-step*2),alpha(im,i+step*2))-a);
 valley+=v/255.;
 }
 return new double[]{rough,valley};
 }
 public static void main(String[]args)throws Exception{
 try(var out=new PrintWriter(new File(args[0],"audit/seams.csv"))){
 out.println("k,sec,zone,rough60,rough61,valley60,valley61");
 for(int k=0;k<=192;k++)for(String group:new String[]{"short","long"}){
 int[] a=read(new File(System.getProperty("prior")),group+"60",k),b=read(new File("."),group+"61",k);
 boolean s=group.equals("short");
 for(int i=0;i<2;i++){
 int l=s?(i==0?135:244):(i==0?335:485),h=s?(i==0?243:399):(i==0?484:560);
 var v=metric(a,l,h);var w=metric(b,l,h);
 out.printf(java.util.Locale.ROOT,"%d,%.4f,%s%d,%.3f,%.3f,%.3f,%.3f%n",k,k/60.,group,i,v[0],w[0],v[1],w[1]);
 }
 }}
 }
}
