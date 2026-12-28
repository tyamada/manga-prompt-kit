package fresh;
import java.io.*;
import java.awt.image.*;
import static java.lang.Math.*;
class Peaks extends Study{
 public static void main(String[]args)throws Exception{
 try(var out=new PrintWriter(new File(args[0],"peaks.csv"))){
 out.println("half,rev,skinColumns,doubleDip,bangFlash,leftFlash,rightFlash");
 BufferedImage[][] buf=new BufferedImage[3][2];
 for(int k=0;k<=192;k++)for(int z=0;z<2;z++){
 var a=buf[k%3][z]=frame(46+z,k);
 int n=0,dup=0;
 for(int x=242;x<538;x++){
 int p=line(a,x);if(p==0)continue;n++;
 for(int d=-14;d<=14;d++){
 if(abs(d)<5)continue;
 int q=p+d;
 double low=l(a.getRGB(x,q)),high=l(a.getRGB(x,(p+q)/2));
 if(low<l(a.getRGB(x,q-1))&&low<=l(a.getRGB(x,q+1))&&high>max(low,l(a.getRGB(x,p)))+18&&l(a.getRGB(x,q+3*Integer.signum(d)))>low+15){dup++;break;}
 }}
 int[] f=new int[3];
 if(k>=2)for(int y=155;y<376;y++)for(int x=232;x<548;x++){
 int p=buf[(k+1)%3][z].getRGB(x,y),b=buf[(k+2)%3][z].getRGB(x,y),q=a.getRGB(x,y);
 if(hair(p)&&hair(q)&&flesh(b)||flesh(p)&&flesh(q)&&hair(b)){
 if(y<272&&abs(x-390)<90)f[0]++;
 if(y>=237&&abs(x-390)>=90)f[x<390?1:2]++;}
 }
 out.println(k+","+(46+z)+","+n+","+dup+","+f[0]+","+f[1]+","+f[2]);
 }}}
}
