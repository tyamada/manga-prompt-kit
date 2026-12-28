import java.io.*;
import java.nio.file.*;
import java.util.*;
import static java.lang.Math.*;
class Local extends Lines{
 static int contrast(int[] a,int[] b,int x0,int x1,int y0,int y1){
 int n=0;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){int p=y*780+x;if(abs(red(a[p])-red(b[p]))>45)n++;}return n;}
 static int area(int[] a,int x0,int x1,int y0,int y1){
 int n=0;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++)if(skin(a[y*780+x]))n++;return n;}
 static void sample(PrintWriter f,int[]a,int[]prev,int[]art,int k,int v){
 int ear=contrast(a,prev,448,550,307,407),part=contrast(a,prev,400,538,122,206),jaw=contrast(a,prev,340,454,422,457);
 int err=0;for(int y=307;y<=407;y++)for(int x=448;x<=550;x++){int p=y*780+x;if(skin(a[p])!=skin(art[p]))err++;}
 int width=0,n=0;
 for(int x=380;x<=414;x++){int y=jaw(a,x);if(y==0)continue;int w=0;while(w<9&&red(a[(y+w)*780+x])<155)w++;if(w<9){n++;width+=w;}}
 f.printf(Locale.ROOT,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%.3f%n",k,v,ear,err,part,jaw,area(a,475,519,148,183),area(a,436,484,138,176),n,n==0?-1:width/(double)n);}
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));int[][] prev=new int[3][];
 try(var f=new PrintWriter("local.csv")){
 f.println("k,version,earStep,earSkinError,partStep,jawStep,skin130,skin185,validWidth,centralDarkWidth");
 for(int k=0;k<=192;k++){
 int[] art=read(Path.of("../v1-turn-r13/hair-art/"+rows.get(k+1).split(",")[1]+"-plain.png"));
 for(int v=0;v<=2;v++){
 var a=v==2?art:read(Path.of(args[v],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(69+v)+"_"+k/2+".png"));
 sample(f,a,k==0?a:prev[v],art,k,v==2?0:69+v);prev[v]=a;
 }}}}}
