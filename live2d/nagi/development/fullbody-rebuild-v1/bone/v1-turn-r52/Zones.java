package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import static java.lang.Math.*;
class Zones extends Measure{
 static int[] tip(int[] im,int anchor){
 var vals=new int[20];int n=0;
 for(int y=222;y<242;y++){
 int best=20,left=0;
 for(int x=anchor-15;x<=anchor+15;x++)if(hair(im[W*y+x])&&!hair(im[W*y+x-1])&&abs(x-anchor)<best){left=x;best=abs(x-anchor);}
 if(left>0)vals[n++]=left;}
 Arrays.sort(vals,0,n);return new int[]{n>=10?vals[n/2]:-1,n};}
 public static void main(String[]args)throws Exception{
 Path dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));
 try(var out=new PrintWriter(dir.resolve("zones.csv").toFile());var tips=new PrintWriter(dir.resolve("tips.csv").toFile())){
 out.println("half,zone,offset,ref,xor51,xor52,loss51,loss52,artStep,step51,step52");
 tips.println("half,seconds,ref,art,artRows,x51,rows51,x52,rows52");
 int[][] prev=null;
 for(int k=0;k<=192;k++){
 int id=0;for(int z=1;z<=96;z++)if(rows.get(z+1).endsWith(",0")&&abs(2*z-k)<abs(2*id-k))id=z;
 var ref=rows.get(id+1).split(",")[2];var name=Baseline.file(k);
 int[][] data={read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile()),read(new File(System.getProperty("prior"),name)),read(new File(name.replace("mid51","mid52")))};
 double[][] s=new double[7][7];
 for(int j=0;j<W*H;j++){
 var a=s[z(j%W,j/W)];int p=data[0][j];
 for(int r=1;r<=2;r++){
 int b=data[r][j];if(hair(p)!=hair(b))a[r-1]++;a[r+1]+=loss(p,b);}
 if(prev!=null)for(int r=0;r<3;r++)if(hair(prev[r][j])!=hair(data[r][j]))a[4+r]++;}
 for(int r=0;r<7;r++){out.print(k+","+r+","+(id-k*.5)+","+ref);for(double v:s[r])out.print(","+v);out.println();}
 if(k>=160&&k<=172){
 tips.print(k+","+k/60.+","+ref);
 for(int r=0;r<3;r++){
 var v=tip(data[r],(int)round(484-(min(166,r==0?id*2:k)-160)*4.1-max(0,(r==0?id*2:k)-166)*2));
 tips.print(","+v[0]+","+v[1]);}
 tips.println();}
 prev=data;
 }}}
}
