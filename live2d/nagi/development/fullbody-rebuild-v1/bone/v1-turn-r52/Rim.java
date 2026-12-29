package fresh;
import java.io.*;
import java.nio.file.*;
import static java.lang.Math.*;
class Rim extends Audit{
 static double grad(int[] a,int j,int step){return ((a[j+step]>>8)&255)-((a[j-step]>>8)&255);}
 static int color(int a,int b){return abs((a&255)-(b&255))+abs((a>>8&255)-(b>>8&255))+abs((a>>16&255)-(b>>16&255));}
 static boolean dark(int c){return (c>>>24)>245&&(c>>16&255)<146&&(c>>8&255)<149&&(c&255)>(c>>16&255)+8;}
 static double avg(double a,double b){return b==0?-1:a/b;}
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));int[][] prev=null,prior=null;
 try(var o=new PrintWriter(dir.resolve("rim.csv").toFile())){
 o.println("half,offset,ref,zone,pixels,changed,mae51,mae52,gradient51,gradient52,step51,step52,intervalError51,intervalError52,brightLost");
 for(int k=0;k<193;k++){
 int id=0;for(int n=1;n<=96;n++)if(rows.get(n+1).endsWith(",0")&&abs(n*2-k)<abs(id*2-k))id=n;
 var ref=rows.get(id+1).split(",")[2];String name=Baseline.file(k);
 int[][] a={Baseline.read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile()),Baseline.read(new File(System.getProperty("prior"),name)),Baseline.read(new File(name.replace("mid51","mid52")))};
 for(int i=0;i<7;i++){
 int[] box=Detail.tiles[i];int count=0,changed=0,lost=0;double[] sum=new double[8];
 for(int y=max(box[1],1);y<box[1]+box[3];y++)for(int x=box[0];x<box[0]+box[2];x++){
 int j=W*y+x;
 if(!hair(a[1][j])&&hair(a[2][j])&&(skin(a[1][j])||(a[1][j]>>>24)<100))lost++;
 if(!dark(a[0][j])||!dark(a[1][j]))continue;
 boolean boundary=false;
 for(int r=1;r<=7&&!boundary;r++)for(int u:new int[]{j-r,j+r,j-W*r,j+W*r}){
 if(u<0||u>=a[1].length)continue; if(i==0?(a[1][u]>>>24)<160:i<=2?skin(a[1][u]):!hair(a[1][u])){boundary=true;break;}
 }
 if(!boundary)continue;
 count++;if(a[1][j]!=a[2][j])changed++;
 for(int v=1;v<=2;v++){
 sum[v-1]+=color(a[0][j],a[v][j])/3.;
 for(int s:new int[]{1,W})sum[v+1]+=.5*abs(grad(a[0],j,s)-grad(a[v],j,s));
 if(prev!=null)sum[v+3]+=color(prev[v][j],a[v][j])/3.;
 if(prior!=null&&id*2==k)sum[v+5]+=abs(color(prior[0][j],a[0][j])-color(prior[v][j],a[v][j]))/3.;
 }}
 o.print(k+","+(id-k*.5)+","+ref+","+Detail.names[i]+","+count+","+changed);
 for(int v=0;v<8;v++)o.print(","+(v>=4&&k==0||v>=6&&id*2!=k?"":avg(sum[v],count)));
 o.println(","+lost);
 }
 if(id*2==k)prior=a;prev=a;
 }}}
}
