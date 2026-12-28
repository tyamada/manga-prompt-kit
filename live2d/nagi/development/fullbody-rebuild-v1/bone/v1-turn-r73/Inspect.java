import java.nio.file.*;
import java.io.*;
import java.util.*;
class Inspect extends Local{
 static int edge(int[] a,int x0,int x1,int y0,int y1){
 int n=0;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 int p=y*780+x;if(x==x0||x==x1)n+=Math.abs(red(a[p])-red(a[p+(x==x0?-1:1)]));
 if(y==y0||y==y1)n+=Math.abs(red(a[p])-red(a[p+(y==y0?-780:780)]));}return n;}
 static void sample(PrintWriter out,int[] a,int[] ref,int k,String name){
 int shade=0;for(int y=360;y<429;y++)for(int x=237;x<336;x++){int c=a[y*780+x];if(red(c)>80&&red(c)>(c&255)&&!skin(c))shade++;}int l=0,r=0,n=0;for(int y=341;y<385;y++){
 int lo=590,hi=0;for(int x=240;x<=456;x++)if(skin(a[y*780+x])){lo=Math.min(lo,x);hi=x;}
 if(hi>lo){l+=lo;r+=hi;n++;}}
 int px=k<80?355:470;
 out.printf(Locale.ROOT,"%d,%s,%.2f,%.2f,%.2f,%d,%d,%d,%d,%d,%d,%d,%d,%d%n",k,name,l/(double)n,r/(double)n,(r-l)/(double)n,area(a,px-20,px+64,130,203),area(a,px-20,px+64,130,169),area(a,270,330,341,399),area(a,440,508,310,395),area(a,320,396,451,476),edge(a,394,405,329,365),edge(a,376,423,386,403),contrast(a,ref,368,430,324,410),shade);
 }
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));boolean test=args.length==2;
 try(var out=new PrintWriter(test?"isolation.csv":"focus.csv")){
 out.println("k,source,cheekLeft,cheekRight,span,partArea,upperPart,leftSkin,rightSkin,leftNeck,noseEdge,mouthEdge,faceChange,shade");
 for(int k=0;k<193;k++){
 if(test&&!List.of(33,35,50,64,102,103,136,140,191,192).contains(k))continue;
 var ref=read(Path.of("../v1-turn-r13/hair-art/"+rows.get(k+1).split(",")[1]+"-plain.png"));
 sample(out,ref,ref,k,"art");
 for(int v=0;v<(test?18:2);v++){
 var f=test&&v>0?"off"+(v-1)+"_"+k+".png":k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(72+v)+"_"+k/2+".png";
 var a=read(Path.of(args[Math.min(v,1)],f));sample(out,a,ref,k,test&&v>0?"off"+(v-1):""+(72+v));}
 }}}
}
