package fresh;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
class Targets extends Audit {
 static int w=780,h=440,n=w*h;
 static int[] load(String f,int y)throws Exception{return ImageIO.read(new File(f)).getRGB(0,y,w,h,null,0,w);}
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static boolean skin(int c){int r=c>>16&255;return (c>>>24)>120&&r>146&&r>(c&255)+8;}
 static boolean[] near(int[] a){
 int[] r=new int[n];boolean[] b=new boolean[n];for(int i=w+1;i<n;i++)r[i]=hair(a[i])?1:Math.min(99,1+Math.min(r[i-1],r[i-w]));
 for(int i=n-w-2;i>=0;i--){r[i]=Math.min(r[i],1+Math.min(r[i+1],r[i+w]));b[i]=r[i]<=16;}return b;}
 public static void main(String[]args)throws Exception{
 String dir=args[0]+"/",out=args[1]+"/";var lines=Files.readAllLines(Path.of(dir+"overall.csv"));

 File old=new File(System.getProperty("prior"));
 for(int k=0;k<=192;k++){
 var ref=lines.get(k+1).split(",")[1];String prefix=old+"/";
 int[] ar=load(dir+"../v1-turn-r13/hair-art/"+ref+"-plain.png",0),front=load(prefix+"front"+k+".png",47),bang=load(prefix+"solo"+k+".png",47),side=load(prefix+"side"+k+".png",47),live=load(prefix+(k%2==0?"ZoomHair"+(398+k/2)+".png":"mid53_"+k/2+".png"),0);
 boolean[] nb=near(bang),ns=near(side),hm=new boolean[n],am=new boolean[n];byte[] p=new byte[n];
 for(int i=0;i<n;i++){hm[i]=hair(live[i]);am[i]=hair(ar[i]);}
 for(int i=w*100;i<395*w;i++){
 if((live[i]>>>24)<245||(!am[i]&&!hm[i]&&flags(hm,i)!=0&&flags(am,i)!=0))p[i]=-1;
 }
 for(int z=0;z<2;z++){
 int lo=z==0?150:420,hi=z==0?360:630;
 int[] v=new int[12];
 for(int y=125;y<365;y++)for(int x=lo;x<hi;x++){
 int i=x+y*w;if(!hair(ar[i])||hair(front[i])||!nb[i]||!ns[i])continue;
 int cnt=0;for(int a=-3;a<=3;a++)for(int b=-3;b<=3;b++)if(hair(ar[i+a+w*b]))cnt++;
 if(cnt<34)continue;

 if(p[i]!=-1&&!hm[i]&&skin(live[i]))p[i]=1;
 }}
 Files.write(Path.of("mask"+k),p);
 }}}
