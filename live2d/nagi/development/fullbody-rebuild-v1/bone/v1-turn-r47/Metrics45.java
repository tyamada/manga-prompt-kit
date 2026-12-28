package fresh;
import java.io.*;import java.nio.file.*;import java.util.*;import javax.imageio.*;import static java.lang.Math.*;
class Metrics45 extends Skin45{
 static class Region{
 boolean[] skin=new boolean[W*500],edge=skin.clone();
 int[] jaw=new int[W],left=new int[500],right=new int[500];int chin=-1;
 double jag,fore;
 Region(File file)throws Exception{
 var v=ImageIO.read(file).getRGB(0,0,W,500,null,0,W);
 for(int j=0;j<v.length;j++)skin[j]=flesh(v[j]);
 for(int y=145;y<381;y++)for(int x=228;x<552;x++){
 int j=y*W+x;if(!skin[j])continue;
 if(!skin[j-1]||!skin[j+1]||!skin[j-W]||!skin[j+W]){
 for(int t=1;t<=6;t++)if(hair(v[j-t])||hair(v[j+t])||hair(v[j-t*W])||hair(v[j+t*W]))edge[j]=true;}}
 for(int x=235;x<546;x++){
 for(int y=409;y>=367;y--)if(light(v[W*y+x])||((v[W*y+x]>>16&255)>226&&flesh(v[W*y+x]))){int t=y;while(t<457&&light(v[W*t+x]))t++;jaw[x]=t-1;break;}
 if(jaw[x]>chin)chin=jaw[x];}
 for(int y=322;y<393;y++){
 int best=0,start=-1,n=0;
 for(int x=227;x<556;x++){
 if(light(v[y*W+x])){if(start<0)start=x;n=0;if(x-start>best){best=x-start;left[y]=start;right[y]=x;}}
 else if(++n>12)start=-1;}}
 jag=rough(jaw,237,544,392);
 double[] s=new double[W*500];for(int j=0;j<s.length;j++)if(skin[j])s[j]=1;
 var smooth=blur(s,1.45);for(int y=151;y<=277;y++)for(int x=232;x<549;x++){int j=y*W+x;
 if((smooth[j]>.5)!=skin[j]&&(hair(v[j])||edge[j]||hair(v[j-2])||hair(v[j+2])))fore++;}
 }
 static double rough(int[] z,int a,int b,int minVal){
 double n=0,d=0;for(int j=a;j<=b;j++)if(min(z[j-2],min(z[j],z[j+2]))>=minVal&&abs(z[j-2]-z[j+2])<10){d+=abs(z[j-2]-2*z[j]+z[j+2]);n++;}return d/max(1,n);}
 }
 static double dist(int[] a,int[] b,int start,int end,int threshold){double n=0,d=0;for(int j=start;j<=end;j++)if(min(a[j],b[j])>=threshold){n++;d+=abs(a[j]-b[j]);}return d/max(n,1);}
 static double boundary(Region a,Region b){
 double sum=0,n=0;for(int j=0;j<a.edge.length;j++)if(a.edge[j]){
 int best=400;for(int dy=-19;dy<=19;dy++)if(dy*dy<best)for(int dx=-19;dx<=19;dx++)if(b.edge[j+dy*W+dx])best=min(best,dx*dx+dy*dy);
 sum+=sqrt(best);n++;}
 return sum/max(n,1);}
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));Region[] prev=null,older=null;
 try(var out=new PrintWriter(d.resolve("face.csv").toFile())){
 out.println("frame,time,ref,offset,rev,jawError,cheekError,chinY,hairEdge20,skinXor,jawRough,forePixels,changeMismatch,oneFrame,edgeMovement");
 for(int i=0;i<=96;i++){
 var r=rows.get(i+1).split(",");Region[] b={new Region(d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile()),new Region(new File(System.getProperty("prior"),"ZoomHair"+(398+i)+".png")),new Region(new File("ZoomHair"+(398+i)+".png"))};
 var a=b[0];
 for(int k=0;k<3;k++){var c=b[k];int area=0,diff=0,blink=0;
 for(int y=146;y<462;y++)for(int x=228;x<552;x++){int j=y*W+x;
 if(a.skin[j]!=c.skin[j])area++;
 if(i>0&&(c.skin[j]!=prev[k].skin[j])!=(a.skin[j]!=prev[0].skin[j]))diff++;
 if(i>1&&c.skin[j]!=prev[k].skin[j]&&c.skin[j]==older[k].skin[j]&&a.skin[j]==prev[0].skin[j]&&a.skin[j]==older[0].skin[j])blink++;}
 out.printf(Locale.ROOT,"%d,%s,%s,%s,%s,%.4f,%.4f,%d,%.4f,%d,%.4f,%.0f,%s,%s,%s%n",i,r[1],r[2],r[3],k==0?"art":k==1?"46":"47",dist(a.jaw,c.jaw,235,545,391),.5*(dist(a.left,c.left,322,392,1)+dist(a.right,c.right,322,392,1)),c.chin,.5*(boundary(c,a)+boundary(a,c)),area,c.jag,c.fore,i>0?""+diff:"",i>1?""+blink:"",i>0?String.format(Locale.ROOT,"%.4f",dist(c.jaw,prev[k].jaw,235,545,391)):"");
 }older=prev;prev=b;
 }}}}
