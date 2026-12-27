import java.util.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Tune60 extends Plates{
 static final String base="../turn-hair-imagegen-v59/";
 static int[][] zones(int i){return switch(i){
 case 3->new int[][]{{505,230,690,275},{105,372,275,445}};
 case 7->new int[][]{{105,196,275,385}};
 case 22->new int[][]{{505,110,680,423},{105,115,275,433}};
 case 8->new int[][]{{550,646,770,933}};
 case 17->new int[][]{{179,797,251,933}};
 default->new int[0][];};}
 static boolean inside(int i,int x,int y){for(int[] z:zones(i))if(x>=z[0]&&y>=z[1]&&x<z[2]&&y<z[3])return true;return false;}
 static int[] read(String f)throws Exception{return ImageIO.read(new File(f)).getRGB(0,0,W,H,null,0,W);}
 static void edit(int n,int[][] p,int r,double v){
  int[] a=p[0],z=zones(n)[r];
  for(int y=z[1];y<z[3];y++)for(int x=z[0];x<z[2];x++){
   int j=y*W+x,k=1;for(int h=2;h<=5;h++)if(p[h][j]!=0){k=h;break;}
   if(k!=1&&k!=5)continue;
   double t=v*ease(min(x-z[0],z[2]-x)/11.)*ease(min(y-z[1],z[3]-y)/13.);
   int c=a[j];boolean hair=Audit.hair(c);
   if((n==8||n==17)&&y>=910)t=1;
   if(t==0)continue;
   if(n==17||n==8){
    boolean left=n==17;
    int row=y*W;
    if(!left&&x<580&&y<824){
     if(y>795&&x>560&&k==1&&Audit.g(c)>140)p[1][j]=blend(p[1][j],c,ease((y-795.)/28));
     continue;
    }
    if(left&&y<841&&x>224)continue;
    if(left&&x>=241||!left&&y>=824&&x<560)continue;
    boolean wedge=left?y>=842&&x>=216-.15*(y-845)&&x<=216+.25*(y-845)
      :y>=843&&x>=574-.23*(y-845)&&x<=574+.28*(y-845);
    if(!left&&x>=665){
     int edge=665;
     while(edge<702&&Audit.g(a[row+edge])>=129)edge++;
     if(edge>=702){
      if(y<720&&x>=663){p[5][j]=0;p[1][j]=c;}
      continue;
     }
     if(x>edge&&y>706){
      p[1][j]=p[1][row+775];
      p[5][j]=Audit.g(c)<238?c:0;
     }else {p[5][j]=0;p[1][j]=blend(p[1][j],c,t);}
    }else if(wedge&&Audit.g(c)<140){
     p[5][j]=c;
    }else if(t>.5){
     p[5][j]=0;p[1][j]=c;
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
  for(int i:new int[]{3,7,8,17,22}){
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
