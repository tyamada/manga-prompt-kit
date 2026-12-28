import java.io.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
import java.util.*;
class Outline62 {
 static final int W=780,H=1344;
 static int[] load(String path)throws Exception{return ImageIO.read(new File(path+".png")).getRGB(0,0,W,H,null,0,W);}
 static boolean on(int c){return (c>>>24)>=128;}
 static int edge(int[] a,int i){return on(a[i])&&(!on(a[i-1])||!on(a[i+1])||!on(a[i-W])||!on(a[i+W]))?1:0;}
 static int[] measure(int[] a,int[] b){
 int overlap=0;for(int i=0;i<a.length;i++)if(on(a[i])&&on(b[i]))overlap++;
 return new int[]{overlap};
 }
 public static void main(String[] args)throws Exception{
 String old=System.getProperty("prior")+"/";var dir=Path.of(args[0],"audit");
 String[] group={"bang","short","long","back"};
 int[][] prev=new int[4][],prior=new int[4][];
 try(var out=new PrintWriter(dir.resolve("outline.csv").toFile());var cross=new PrintWriter(dir.resolve("overlap.csv").toFile())){
 out.println("k,sec,group,area61,area62,perimeter61,perimeter62,outlineXor,shapeXor,step61,step62,above400_61,above400_62,center62,center61");
 cross.println("k,sec,first,second,overlap61,overlap62");
 for(int k=0;k<=192;k++){
 for(int j=0;j<4;j++){
 String s=group[j];int[] a=load(old+s+(j==3?"":"61")+k),b=load(s+(j==3?"":"62")+k);
 int[] v=new int[12];
 for(int i=W+1;i<a.length-W-1;i++){
 boolean p=on(a[i]),q=on(b[i]);
 int u=edge(a,i),z=edge(b,i);
 if(p)v[0]++;if(q)v[1]++;v[2]+=u;v[3]+=z;if(u!=z)v[4]++;
 if(p!=q)v[5]++;
 if(k>0){if(on(prior[j][i])!=p)v[6]++;if(on(prev[j][i])!=q)v[7]++;}
 if(i<400*W){if(p)v[8]++;if(q)v[9]++;}
 if(i%W>=350&&i%W<430&&i/W>=500&&i/W<950){if(q)v[10]++;if(p)v[11]++;}
 }
 out.printf(Locale.ROOT,"%d,%.4f,%s",k,k/60.,s);for(int x:v)out.print(","+x);out.println();
 prev[j]=b;prior[j]=a;
 for(int m=0;m<j;m++)cross.printf(Locale.ROOT,"%d,%.4f,%s,%s,%d,%d%n",k,k/60.,group[m],s,measure(prior[j],prior[m])[0],measure(prev[j],prev[m])[0]);
 }
 if(k%20==0){out.flush();cross.flush();System.out.println(k);}
 }}}
}
