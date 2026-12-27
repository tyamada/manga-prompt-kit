package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
class Forehead extends Audit{
 static boolean light(int p){return skin(p)&&(p>>8&255)>134;}
 static int[] measure(int[] raw){
 boolean[] seen=new boolean[W*H];int[] queue=new int[W*H];int top=225,tip=-1,spots=0,area=0,max=0;
 for(int y=95;y<=224;y++)for(int x=318;x<=598;x++){
 int start=y*W+x;if(seen[start]||!light(raw[start]))continue;
 int n=1;queue[0]=start;seen[start]=true;boolean reaches=false,edge=false;
 for(int k=0;k<n;k++){
 int j=queue[k];if(j/W==224)reaches=true;
 if(j%W==318||j%W==598)edge=true;
 for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int l=j+W*dy+dx;
 if(l/W<95||l/W>224||l%W<318||l%W>598||seen[l]||!light(raw[l]))continue;
 queue[n++]=l;seen[l]=true;}}
 if(reaches&&n>=120&&y<top){top=y;tip=x;}
 if(!reaches&&!edge&&n>=9){spots++;area+=n;max=Math.max(n,max);}
 }
 return new int[]{tip,top,spots,area,max};}
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 try(var log=new PrintWriter(d.resolve("forehead.csv").toFile())){
 log.println("frame,seconds,source,x,y,isolatedCount,isolatedPixels,largest");
 for(int i=0;i<97;i++){
 var row=rows.get(i+1).split(",");int k=0;
 for(File f:List.of(d.resolve("../v1-turn-r13/hair-art/"+row[2]+"-plain.png").toFile(),new File("ZoomOldHair"+(398+i)+".png"),new File("ZoomHair"+(398+i)+".png"))){
 int[] a=measure(ImageIO.read(f).getRGB(0,0,W,H,null,0,W));
 log.println(i+","+row[1]+","+new String[]{"art","r38","r39"}[k++]+","+a[0]+","+a[1]+","+a[2]+","+a[3]+","+a[4]);}}}}
}
