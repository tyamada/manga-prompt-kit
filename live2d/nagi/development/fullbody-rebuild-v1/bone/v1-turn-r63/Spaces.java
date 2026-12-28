package fresh;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Spaces extends Audit{
 static int[] read(String file)throws Exception{return ImageIO.read(new File(file)).getRGB(0,47,W,H,null,0,W);}
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter(new File(args[0],"audit/alpha.csv"));var f=new PrintWriter(new File(args[0],"audit/candidates.csv"))){
 out.println("k,group,clearPixels62,noNearbyGap,atLeast3px,noNearbyClear");
 f.println("k,x,y,area,oldAlpha,newAlpha,minAlphaWithin2,neighborX,neighborY");
 var candidates=new HashMap<Integer,ArrayList<int[]>>();
 for(String s:new String[]{"LongGaps","HalfLongGaps"})for(String line:Files.readAllLines(Path.of(s+".log")))if(line.startsWith("OPEN,")){
 var a=line.split(",");if(!a[5].equals("0"))continue;
 int k=2*Integer.parseInt(a[1])+(s.startsWith("Half")?1:0);
 candidates.computeIfAbsent(k,v->new ArrayList<>()).add(new int[]{Integer.parseInt(a[2]),Integer.parseInt(a[3]),Integer.parseInt(a[4])});}
 for(int k=0;k<193;k++)for(String group:new String[]{"long","back"}){
 boolean side=group.equals("long");int[] a=read(System.getProperty("prior")+"/"+group+(side?"62":"")+k+".png"),b=read(group+(side?"63":"")+k+".png");
 boolean[] fg=new boolean[a.length],now=new boolean[b.length];
 for(int i=0;i<a.length;i++){fg[i]=a[i]<0;now[i]=b[i]<0;}
 int clear=0,missing=0,wide=0,closed=0;
 for(int y=10;y<H-10;y++)for(int x=12;x<W-12;x++){
 int j=y*W+x;if((a[j]>>>24)>32||flags(fg,j)==0)continue;clear++;
 boolean match=false,open=false;
 for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++)if(dx*dx+dy*dy<=4){int p=j+dx+W*dy;if(!now[p]){open=true;if(flags(now,p)!=0)match=true;}}
 if(!match)missing++;if(!open){int dist=999;for(int u=-7;u<=7;u++)for(int v=-7;v<=7;v++)if(!now[j+u+v*W])dist=Math.min(dist,u*u+v*v);System.out.println("DETAIL "+k+" "+x+" "+y+" "+Math.sqrt(dist));closed++;if(!fg[j-1]&&!fg[j+1])wide++;}}
 out.println(k+","+group+","+clear+","+missing+","+wide+","+closed);
 if(side&&candidates.containsKey(k))for(int[] r:candidates.get(k)){
 int j=W*r[1]+r[0],best=255,u=0,v=0;
 for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++)if(dx*dx+dy*dy<=4){int val=b[j+dx+dy*W]>>>24;if(val<best){best=val;u=dx;v=dy;}}
 f.println(k+","+r[0]+","+r[1]+","+r[2]+","+(a[j]>>>24)+","+(b[j]>>>24)+","+best+","+(r[0]+u)+","+(r[1]+v));}
 }}}}
