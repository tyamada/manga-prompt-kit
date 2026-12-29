import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Lines{
 static int red(int c){return c>>16&255;}
 static boolean skin(int c){return red(c)>153&&red(c)-(c&255)>16;}
 static int[] read(Path p)throws Exception{return ImageIO.read(p.toFile()).getRGB(0,0,780,510,null,0,780);}
 static int[] measure(int[] a,int[] prev){
 int[] v=new int[20];int p=0;
 for(int[] box:new int[][]{{250,100,570,224},{220,327,565,410},{270,410,525,457},{300,451,480,476}}){
 int dif=0,mask=0;
 for(int y=box[1];y<box[3];y++)for(int x=box[0];x<box[2];x++){int i=y*780+x;if(abs(red(a[i])-red(prev[i]))>45)dif++;if(skin(a[i])!=skin(prev[i]))mask++;}
 v[p++]=dif;v[p++]=mask;}
 for(int y=100;y<224;y++){int n=0;for(int x=240;x<570;x++){if(skin(a[y*780+x]))n++;else n=0;if(n==5){v[8]=x-2;v[9]=y;break;}}if(n==5)break;}
 for(int y:new int[]{452,460,474}){int l=390,r=390;while(l>290&&skin(a[y*780+l]))l--;while(r<490&&skin(a[y*780+r]))r++;
 v[p+2]=r<=l?-1:l+1;v[p+3]=max(0,r-l-1);p+=2;}
 int[] dy=new int[160];int n=0,peak=0;
 for(int x=310;x<470;x++){
 int y=jaw(a,x),z=jaw(prev,x);
 if(y>0){peak=max(peak,y);if(z>0)dy[n++]=abs(y-z);}}
 Arrays.sort(dy,0,n);v[16]=peak;v[17]=n;v[18]=dy[n/2];v[19]=dy[n*9/10];return v;}
 static int jaw(int[] a,int x){
 for(int y=407;y<452;y++){int i=y*780+x;if(red(a[i])<155&&skin(a[i-4*780])&&skin(a[i-7*780]))return y;}return 0;}
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("../v1-turn-r68/overall.csv"));var map=new HashMap<String,int[]>();
 try(var f=new PrintWriter("lines.csv")){
 f.print("k,time,id,offset");for(String s:new String[]{"live","art"})for(String h:"foreRGB,foreSkin,sideRGB,sideSkin,chinRGB,chinSkin,neckRGB,neckSkin,x,y,x452,w452,x460,w460,x474,w474,chinBottom,nLine,medianDY,p90DY".split(","))f.print(","+s+h);f.println();
 int[] old=null,prior=null;
 for(int k=0;k<=192;k++){
 var a=read(Path.of(args[0],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid68_"+k/2+".png"));String[] r=rows.get(k+1).split(",");if(!map.containsKey(r[1]))map.put(r[1],read(Path.of("../v1-turn-r13/hair-art/"+r[1]+"-plain.png")));var b=map.get(r[1]);
 f.printf(Locale.ROOT,"%d,%.4f,%s,%.4f",k,k/60.,r[1],Double.parseDouble(r[2])/30);
 for(int[] m:new int[][]{measure(a,k==0?a:old),measure(b,k==0?b:prior)})for(int z:m)f.print(","+z);f.println();old=a;prior=b;
 }}}}
