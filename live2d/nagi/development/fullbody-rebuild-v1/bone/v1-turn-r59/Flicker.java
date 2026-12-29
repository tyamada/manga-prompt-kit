import java.io.*;
import javax.imageio.*;
class Flicker {
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter("flicker.csv")){
 out.println("rev,k,seconds,toggle,alphaReverse,softEdgeReverse");
 for(int rev:new int[]{58,59}){
 int[] a=null,b=null;
 for(int k=0;k<193;k++){
 var f=new File(args[rev-58],"short"+rev+k+".png");
 var c=ImageIO.read(f).getRGB(0,0,780,1344,null,0,780);
 if(a!=null){
 int one=0,d=0,soft=0;
 for(int i=0;i<c.length;i++){
 int x=a[i]>>>24,y=b[i]>>>24,z=c[i]>>>24;
 if((x<128)!=(y<128)&&(y<128)!=(z<128))one++;
 int v=(Math.abs(x-y)+Math.abs(y-z)-Math.abs(x-z))/2;
 d+=v;if(y>0&&y<255)soft+=v;
 }
 out.printf("%d,%d,%.4f,%d,%d,%d%n",rev,k-1,(k-1)/60.,one,d,soft);
 }
 a=b;b=c;
 }}}
 }}
