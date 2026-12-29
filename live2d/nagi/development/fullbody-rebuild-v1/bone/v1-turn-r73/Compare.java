import java.nio.file.*;
import java.io.*;
import static java.lang.Math.*;
class Compare extends Lines{
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));
 try(var f=new PrintWriter("compare.csv")){
 f.println("k,id,version,forehead,cheek,chin,neck,jawSamples,jawMeanPx,jawDark,neckCenter");
 for(int k=0;k<=192;k++){
 String ref=rows.get(k+1).split(",")[1];
 int[] a=read(Path.of("../v1-turn-r13/hair-art/"+ref+"-plain.png"));
 for(int v=0;v<2;v++){
 int[] b=read(Path.of(args[v],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(72+v)+"_"+k/2+".png"));
 f.print(k+","+ref+","+(72+v));
 for(int[] box:new int[][]{{250,100,570,224},{220,327,565,410},{270,410,525,457},{300,451,480,476}}){
 int delta=0;
 for(int y=box[1];y<box[3];y++)for(int x=box[0];x<box[2];x++){int p=780*y+x;if(skin(a[p])!=skin(b[p]))delta++;}
 f.print(","+delta);}
 int n=0,sum=0,dark=0;
 for(int x=310;x<470;x++){
 int y=jaw(a,x),z=jaw(b,x);
 if(y>0&&z>0){n++;sum+=abs(y-z);dark+=255-red(b[z*780+x]);}}
 int[] t=measure(b,b);
 f.printf(java.util.Locale.ROOT,",%d,%.3f,%.3f,%.1f%n",n,sum/(double)n,dark/(double)n,t[12]+t[13]*.5);
 }}}}}
