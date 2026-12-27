import java.util.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Tune53 extends Plates{
 static final String base="../turn-hair-imagegen-v52/";
 static int[][] zones(int i){return switch(i){
 case 5->new int[][]{{309,451,472,549}};
 case 7->new int[][]{{221,303,267,373}};
 case 27->new int[][]{{493,300,558,369},{289,304,366,387},{315,447,474,550}};
 case 30->new int[][]{{322,452,467,545},{279,307,335,391},{467,844,535,927}};
 default->new int[0][];};}
 static boolean inside(int i,int x,int y){for(int[] z:zones(i))if(x>=z[0]&&y>=z[1]&&x<z[2]&&y<z[3])return true;return false;}
 static int[] read(String f)throws Exception{return ImageIO.read(new File(f)).getRGB(0,0,W,H,null,0,W);}
 static void edit(int n,int[][] p,int r,double v){
  int[] a=p[0],z=zones(n)[r];
  for(int y=z[1];y<z[3];y++)for(int x=z[0];x<z[2];x++){
   int j=y*W+x,k=1;for(int h=2;h<=5;h++)if(p[h][j]!=0){k=h;break;}
   if(k==4)continue;
   double t=v*ease(min(x-z[0],z[2]-x)/11.)*ease(min(y-z[1],z[3]-y)/13.);
   if(t==0)continue;
   int c=a[j];boolean hair=Audit.hair(c);
   if(n==30&&y>800){
    if(k==1&&Audit.g(c)>164&&Audit.g(p[1][j])>144){
     double dist=abs(x-496-(y-897)*.45);
     if(dist<10)p[1][j]=blend(p[1][j],c,t*ease((10-dist)/5)*ease((y-880.)/10)*ease((916.-y)/10));
    }
    continue;
   }
   if(y<312)continue;
   if(y>445){
    if(k==1&&!hair&&Audit.g(c)>100)p[1][j]=blend(p[1][j],c,t);
    else if(k==5&&hair)p[k][j]=blend(p[k][j],c,t);
    continue;
   }
   if(k==1){
    if(t>.45&&(x<370||x>480)&&y<370&&y>317&&(hair||Audit.g(c)<166&&(Audit.hair(a[j-1])||Audit.hair(a[j+1])||Audit.hair(a[j-W]))))p[3][j]=c;
    else if(n==7&&!hair&&Audit.g(c)>200&&Audit.g(p[1][j])>190)p[1][j]=blend(p[1][j],c,t);
   }else if(hair)p[k][j]=blend(p[k][j],c,t);
   else if(Audit.skin(c)&&t>.52&&k!=2&&Audit.g(c)>162){p[k][j]=0;p[1][j]=c;}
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
  for(int i:new int[]{5,7,27,30}){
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
