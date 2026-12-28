import java.io.*;
import java.nio.file.*;
import java.util.*;
class Outline extends Lines {
 static int left(int[] a,int y){
 int n=0;for(int x=230;x<395;x++){n=skin(a[y*780+x])?n+1:0;if(n==5)return x-4;}return -1;}
 public static void main(String[]args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));
 try(var out=new PrintWriter("outline.csv")){
 out.println("k,source,left391,left399,upperMAE,lowerMAE,upperSigned,lowerSigned,lowerSamples");
 for(int k=0;k<=192;k++){
 var ref=read(Path.of("../v1-turn-r13/hair-art/"+rows.get(k+1).split(",")[1]+"-plain.png"));
 for(int i=-1;i<2;i++){
 var a=i<0?ref:read(Path.of(args[i],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(73+i)+"_"+k/2+".png"));
 double[] mae={0,0},signed={0,0};int[] count={0,0};
 for(int y=341;y<=425;y++){int u=left(a,y),v=left(ref,y);if(u<0||v<0)continue;
 int j=y<385?0:1;mae[j]+=Math.abs(u-v);signed[j]+=u-v;count[j]++;}
 out.printf(Locale.ROOT,"%d,%s,%d,%d,%.3f,%.3f,%.3f,%.3f,%d%n",k,i<0?"art":73+i,left(a,391),left(a,399),mae[0]/count[0],mae[1]/count[1],signed[0]/count[0],signed[1]/count[1],count[1]);
 }}}}}
