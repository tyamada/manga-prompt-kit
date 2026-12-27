package fresh;
import java.io.*;
import javax.imageio.*;
import java.nio.file.*;
import java.util.*;
public class Holes{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);
 try(var out=new PrintWriter(d.resolve("gaps.csv").toFile())){
 out.println("frame,side,enclosedPx2,largestPx2,centerX,centerY,width,height");
 for(String row:Files.readAllLines(d.resolve("../v1-turn-r29/frames.csv"))){
 if(!row.endsWith(",0"))continue;
 int t=Integer.parseInt(row.split(",")[0]);var im=ImageIO.read(new File("ZoomHair"+t+".png"));
 int w=im.getWidth(),h=im.getHeight();int[] a=im.getRGB(0,0,w,h,null,0,w),q=new int[w*h];
 int[][] s=new int[2][6];
 for(int p=0;p<a.length;p++)if((a[p]>>>24)<128){
 int n=1;q[0]=p;a[p]=-1;int l=w,r=0,u=h,b=0;
 for(int i=0;i<n;i++){
 int x=q[i]%w,y=q[i]/w;l=Math.min(l,x);r=Math.max(r,x);u=Math.min(u,y);b=Math.max(b,y);
 for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){
 int z=q[i]+j*w+k;if(x+k>=0&&x+k<w&&y+j>=0&&y+j<h&&(a[z]>>>24)<128){a[z]=-1;q[n++]=z;}
 }
 }
 if(l==0||r==w-1||u==0||b==h-1||l+r<570||l+r>1350||u+b<400||u+b>1000)continue;
 var v=s[l+r<960?0:1];v[0]+=n;if(n>v[1]){v[1]=n;v[2]=l+r;v[3]=u+b;v[4]=r-l+1;v[5]=b-u+1;}
 }
 for(int j=0;j<2;j++){var v=s[j];out.printf(Locale.ROOT,"%d,%s,%.2f,%.2f,%s,%s,%.2f,%.2f%n",t-398,j==0?"L":"R",v[0]/9.,v[1]/9.,v[1]>0?String.format(Locale.ROOT,"%.2f",(v[2]-960)/6.):"",v[1]>0?String.format(Locale.ROOT,"%.2f",v[3]/6.):"",v[4]/3.,v[5]/3.);}
 }
 }
 }
}
