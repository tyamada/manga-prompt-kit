package fresh;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;
class Outer64 extends Audit{
 static int[] read(File f,int y)throws Exception{return ImageIO.read(f).getRGB(0,y,W,H,null,0,W);}
 static int outer(int[] im,int y,int side){
 for(int i=40;i<274;i++){int x=side==0?i:779-i;if(hair(im[y*W+x]))return x;}return -1;}
 static double center(int[] im,int y,int side){
 int n=0;double s=0;for(int v=y-7;v<=y+7;v++)for(int u=390*side;u<390*(side+1);u++)if(im[v*W+u]<0){s+=u;n++;}return n>0?s/n:-1;}
 public static void main(String[]args)throws Exception{
 Path d=Path.of(args[0]);var row=Files.readAllLines(d.resolve("overall.csv"));String old=System.getProperty("prior");
 try(var out=new PrintWriter(d.resolve("audit/outer.csv").toFile());var detail=new PrintWriter(d.resolve("audit/fall.csv").toFile())){
 out.println("k,side,matchedRows,sumError63,sumError64,changedPixels,miss63,miss64");detail.println("k,side,y,artX,x63,x64");
 for(int k=0;k<193;k++){
 String file="ZoomHair"+(398+k/2)+".png";
 int[] a=read(d.resolve("../v1-turn-r13/hair-art/"+row.get(k+1).split(",")[1]+"-plain.png").toFile(),0);
 int[] b=read(new File(old,k%2==0?file:"mid63_"+k/2+".png"),0),c=read(new File(k%2==0?file:"mid64_"+k/2+".png"),0);
 int[] al=read(d.resolve("../../artwork/turn-hair-imagegen-v61/layers/long/"+String.format("f%03d.png",(k+2)/6*3)).toFile(),0);
 int[] bl=read(new File(old,"long63"+k+".png"),47),cl=read(new File("long64"+k+".png"),47);
 for(int h=0;h<2;h++){
 int n=0,s=0,t=0,diff=0,m=0,p=0;
 for(int y=256;y<=540;y++){
 int r=outer(a,y,h),u=outer(b,y,h),v=outer(c,y,h);
 if(r>=0&&u<0)m++;if(r>=0&&v<0)p++;
 if(r>=0&&u>=0&&v>=0){n++;s+=Math.abs(r-u);t+=Math.abs(r-v);}
 for(int x=390*h;x<390*(h+1);x++)if(b[y*W+x]!=c[y*W+x])diff++;}
 out.println(k+","+h+","+n+","+s+","+t+","+diff+","+m+","+p);
 for(int y:new int[]{420,510,600,700,760,880,925})detail.printf(Locale.ROOT,"%d,%d,%d,%.2f,%.2f,%.2f%n",k,h,y,center(al,y-47,h),center(bl,y-47,h),center(cl,y-47,h));
 }}}}}
