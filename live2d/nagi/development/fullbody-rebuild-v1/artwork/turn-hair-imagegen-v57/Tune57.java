import java.util.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Tune57 extends Plates{
 static final String base="../turn-hair-imagegen-v56/";
 static int[][] zones(int i){return switch(i){
 case 12->new int[][]{{108,136,217,444},{537,135,657,236}};
 case 14->new int[][]{{631,580,778,933}};
 case 16->new int[][]{{110,310,215,391},{110,135,215,236},{537,225,657,389}};
 default->new int[0][];};}
 static boolean inside(int i,int x,int y){for(int[] z:zones(i))if(x>=z[0]&&y>=z[1]&&x<z[2]&&y<z[3])return true;return false;}
 static int[] read(String f)throws Exception{return ImageIO.read(new File(f)).getRGB(0,0,W,H,null,0,W);}
 static void edit(int n,int[][] p,int r,double v){
  int[] a=p[0],z=zones(n)[r];
  for(int y=z[1];y<z[3];y++)for(int x=z[0];x<z[2];x++){
   int j=y*W+x,k=1;for(int h=2;h<=5;h++)if(p[h][j]!=0){k=h;break;}
   if(k!=1&&k!=5)continue;
   double t=v*ease(min(x-z[0],z[2]-x)/11.)*ease(min(y-z[1],z[3]-y)/13.);
   if(t==0&&n!=14)continue;
   int c=a[j];boolean hair=Audit.hair(c);
   if(n==14){
    int row=y*W,edge=643;
    if(y<706){
     for(int u=644;u<=696;u++)if(Audit.g(a[row+u])<Audit.g(a[row+edge]))edge=u;
    }else{
     edge=670;while(edge<692&&Audit.g(a[row+edge])>120)edge++;
     if(Audit.g(a[row+edge+1])<Audit.g(a[row+edge]))edge++;
    }
    double w=ease((y-580.)/14)*ease((x-631.)/14);
    if(y<706){
     if(k==1)p[1][j]=blend(p[1][j],c,w);
    }else if(x<=edge){
     p[5][j]=0;
     p[1][j]=blend(p[1][j],c,w);
    }else{
     p[1][j]=x==edge+1?blend(p[1][row+778],a[row+edge],.25):p[1][row+778];
     p[5][j]=Audit.g(c)<233?c:0;
    }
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
  for(int i:new int[]{12,14,16}){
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
