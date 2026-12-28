import javax.imageio.*;
import java.io.*;
class Cover {
 static int[] read(String id,int k)throws Exception{return ImageIO.read(new File(id+"62"+k+".png")).getRGB(0,0,780,510,null,0,780);}
 public static void main(String[] args)throws Exception{
 try(var f=new PrintWriter(new File(args[0],"cover.csv"))){
 f.println("k,side,group,shared128,shared16,minTaxicab128");
 for(int k=0;k<=192;k++){
 int[] a=read("bang",k),d=new int[a.length];
 for(int i=0;i<a.length;i++)d[i]=(a[i]>>>24)>=128?0:Math.min(i<780?2000:d[i-780],i%780==0?2000:d[i-1])+1;
 for(int i=a.length-1;i>=0;i--)d[i]=Math.min(d[i],1+Math.min(i>=a.length-780?2000:d[i+780],i%780==779?2000:d[i+1]));
 for(String id:new String[]{"short","long"}){
 int[] b=read(id,k);
 for(int side=0;side<2;side++){
 int n=0,m=0,near=9999;
 for(int i=0;i<b.length;i++)if((i%780)/390==side){
 if((b[i]>>>24)>=128){near=Math.min(near,d[i]);if(d[i]==0)n++;}
 if((b[i]>>>24)>=16&&(a[i]>>>24)>=16)m++;
 }
 f.println(k+","+side+","+id+","+n+","+m+","+near);
 }
 }
 }}}
}
