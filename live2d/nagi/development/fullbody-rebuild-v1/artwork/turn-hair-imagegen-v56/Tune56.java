import java.util.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Tune56 extends Plates{
 static final String base="../turn-hair-imagegen-v55/";
 static int[][] zones(int i){return switch(i){
 case 6->new int[][]{{94,513,222,626},{549,450,670,519},{518,553,664,622}};
 case 13->new int[][]{{114,155,207,332},{520,179,663,390},{298,451,486,543}};
 default->new int[0][];};}
 static boolean inside(int i,int x,int y){for(int[] z:zones(i))if(x>=z[0]&&y>=z[1]&&x<z[2]&&y<z[3])return true;return false;}
 static int[] read(String f)throws Exception{return ImageIO.read(new File(f)).getRGB(0,0,W,H,null,0,W);}
 static void edit(int n,int[][] p,int r,double v){
  int[] a=p[0],z=zones(n)[r];
  for(int y=z[1];y<z[3];y++)for(int x=z[0];x<z[2];x++){
   int j=y*W+x,k=1;for(int h=2;h<=5;h++)if(p[h][j]!=0){k=h;break;}
   if(k!=1&&k!=5)continue;
   double t=v*ease(min(x-z[0],z[2]-x)/11.)*ease(min(y-z[1],z[3]-y)/13.);
   if(t==0)continue;
   int c=a[j];boolean hair=Audit.hair(c);
   if(n==13&&r==2){
    if(k==1&&!hair)p[1][j]=blend(p[1][j],c,t);
    if(k==1&&hair&&t>.5&&Audit.g(c)<134&&Audit.g(p[1][j])>145)p[5][j]=c;
    if(k==5&&hair)p[5][j]=blend(p[5][j],c,t);
    continue;
   }
   {
    if(k==1&&t>.5&&Audit.g(c)<210&&Audit.g(p[1][j])>215&&(hair||Audit.hair(a[j-1])||Audit.hair(a[j+1])))p[5][j]=c;
    if(k==5){
     if(hair||Audit.g(c)<=215&&Audit.g(p[1][j])>215)p[5][j]=blend(p[5][j],c,t);
     else if(t>.5&&Audit.g(c)>200&&Audit.g(p[1][j])>215)p[5][j]=0;
    }
   }
  }
 }
 static int[] merge(int[][] p){int[] b=p[1].clone();for(int k=5;k>=2;k--)for(int j=0;j<b.length;j++)if(p[k][j]!=0)b[j]=p[k][j];return b;}
 static String name(int i){return String.format("f%03d",3*i);}
 static int[][] load(int i)throws Exception{
  int[][] p=new int[6][];for(int k=0;k<6;k++)p[k]=read(base+(k>1?"layers/":"")+parts[k]+"/"+name(i)+".png");return p;
 }
 static void apply(int i,int[][] p){
  for(int r=0;r<zones(i).length;r++)edit(i,p,r,1);
 }
 public static void main(String[] args)throws Exception{
  var log=Files.readAllLines(Path.of(base+"stack.csv"));
  for(int i:new int[]{6,13}){
   int[][] p=load(i);apply(i,p);String file=name(i);
   save("bare",file,p[1]);
   int[] count=new int[6];
   for(int k=2;k<=5;k++){
    save("layers/"+parts[k],file,p[k]);int[] solo=p[1].clone();
    for(int j=0;j<solo.length;j++)if(p[k][j]!=0){solo[j]=p[k][j];count[k]++;}
    save(parts[k],file,solo);
   }
   int[] b=merge(p);save("composite",file,b);
   int d=0;for(int j=0;j<b.length;j++)if(b[j]!=p[0][j])d++;
   log.set(i+1,String.format("%d,%d,%d,%d,%d,0,%d",3*i,count[2],count[3],count[4],count[5],d));
  }
  Files.write(Path.of("stack.csv"),log);
 }
}
