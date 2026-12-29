import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;
class Join62{
 static int W=780;
 static int[] read(String id,boolean prior,int h)throws Exception{
 return ImageIO.read(new File(prior?System.getProperty("prior"):".",id+".png")).getRGB(0,0,W,h,null,0,W);}
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter(new File(args[0],"audit/junction.csv"));var diff=new PrintWriter(new File(args[0],"audit/visible.csv"))){
 out.println("k,group,side,firstY,lastY,connectedToOldBody,added128,lost128");
 diff.println("k,diffRGBA,maxChannelDelta,alphaChanges");
 for(int k=0;k<193;k++){
 String zoom="ZoomHair"+(398+k/2);
 int[] p=read(k%2==0?zoom:"mid61_"+k/2,true,933),q=read(k%2==0?zoom:"mid62_"+k/2,false,933);
 int n=0,max=0,alpha=0;
 for(int i=0;i<p.length;i++)if(p[i]!=q[i]){
 n++;if(p[i]>>>24!=q[i]>>>24)alpha++;
 for(int j=0;j<=24;j+=8)max=Math.max(max,Math.abs((p[i]>>j&255)-(q[i]>>j&255)));}
 diff.println(k+","+n+","+max+","+alpha);
 for(String group:new String[]{"short","long"}){
 int[] a=read(group+"61"+k,true,640),b=read(group+"62"+k,false,640);
 int[] queue=new int[a.length];
 for(int side=0;side<=1;side++){
 int x0=390*side,add=0,lost=0,top=640,bottom=0,match=0;
 for(int y=0;y<640;y++)for(int x=x0;x<x0+390;x++){
 int i=y*W+x;boolean was=a[i]<0,is=b[i]<0;
 if(was&&!is)lost++;if(!was&&is)add++;
 if(is)top=Math.min(top,y);}
 int count=0;
 for(int y=top;y<=Math.min(639,top+5);y++)for(int x=x0;x<x0+390;x++)if(b[y*W+x]<0){queue[count++]=y*W+x;b[y*W+x]=0;}
 for(int t=0;t<count;t++){
 int i=queue[t];bottom=Math.max(bottom,i/W);if(a[i]<0)match++;
 for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int j=i+dy*W+dx;if(j<0||j>=a.length||j%W<x0||j%W>=x0+390||b[j]>=0)continue;
 queue[count++]=j;b[j]=0;}}
 out.println(k+","+group+","+side+","+top+","+bottom+","+match+","+add+","+lost);
 }}}}}
}
