package fresh;
import java.io.*;
import java.nio.file.*;
import java.awt.image.*;
import java.util.*;
import javax.imageio.ImageIO;
public class Outline {
 static final int W=780,H=933,N=W*H;
 static class MapEdge {
  boolean[] mask=new boolean[N],edge=new boolean[N];int[] dist=new int[N];
  MapEdge(BufferedImage im){
   for(int p=0;p<N;p++)mask[p]=Hair.hair(im.getRGB(p%W,p/W));
   // Retain connected hair regions and separated long locks. Exclude isolated eye and clothing detail.
   boolean[] seen=new boolean[N];int[] queue=new int[N];
   for(int seed=0;seed<N;seed++)if(mask[seed]&&!seen[seed]){
    int n=1;queue[0]=seed;seen[seed]=true;
    int top=seed/W,bottom=top;
    for(int k=0;k<n;k++){
     int p=queue[k];bottom=Math.max(bottom,p/W);
     for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
      int q=p+i+j*W;
      if(q>=0&&q<N&&p%W+i>=0&&p%W+i<W&&mask[q]&&!seen[q]){queue[n++]=q;seen[q]=true;}
     }
    }
    long sumX=0;for(int q=0;q<n;q++)sumX+=queue[q]%W-390;
    if(n<320||top>235&&bottom-top<140||top>480&&Math.abs(sumX/(double)n)<90)
     for(int k=0;k<n;k++)mask[queue[k]]=false;
   }
   Arrays.fill(dist,99999);
   for(int p=W+1;p<N-W-1;p++){
    edge[p]=mask[p]&&(!mask[p-1]||!mask[p+1]||!mask[p-W]||!mask[p+W]);
    if(edge[p])dist[p]=0;
   }
   for(int p=W+1;p<N-W-1;p++)pass(p,1);
   for(int p=N-W-2;p>W;p--)pass(p,-1);
  }
  void pass(int p,int s){
   dist[p]=Math.min(dist[p],Math.min(10+Math.min(dist[p-s],dist[p-W*s]),14+Math.min(dist[p-W*s+1],dist[p-W*s-1])));
  }
 }
 static PrintWriter out;static int frame;static String row;
 static void part(String name,int x,int y,int x2,int y2,MapEdge a,MapEdge b,MapEdge c){
  out.print(frame+","+row+","+name+","+x+","+y+","+x2+","+y2);
  for(MapEdge m:new MapEdge[]{b,c}){
   int n=0;long d=0;int[] hist=new int[10001];
   for(int j=3*y;j<3*y2;j++)for(int i=390+3*x;i<390+3*x2;i++){
    int p=j*W+i;
    if(a.edge[p]){n++;d+=m.dist[p];hist[Math.min(10000,m.dist[p])]++;}
    if(m.edge[p]){n++;d+=a.dist[p];hist[Math.min(10000,a.dist[p])]++;}
   }
   int h=0,k=0;while(h<n*.95)h+=hist[k++];
   if(n==0)out.print(",0,,");else out.printf(Locale.ROOT,",%d,%.3f,%.3f",n,d/(30.*n),(k-1)/30.);
  }
  out.println();
 }
 public static void main(String[] args)throws Exception{
  var d=Path.of(args[0]);var art=d.resolve("../v1-turn-r13/hair-art");
  var rows=Files.readAllLines(d.resolve("frames.csv"));
  var points=Files.readAllLines(art.resolve("frames.csv"));
  Files.createDirectories(d.resolve("outline"));
  out=new PrintWriter(d.resolve("outline.csv").toFile());
  out.println("frame,time,id,offset,part,x0,y0,x1,y1,count29,mean29,p9529,count30,mean30,p9530");
  for(frame=0;frame<97;frame++){
   row=rows.get(frame+1).split(",",2)[1];
   var a=new MapEdge(ImageIO.read(art.resolve(row.split(",")[1]+"-plain.png").toFile()));
   var b=new MapEdge(ImageIO.read(new File("ZoomOldHair"+(398+frame)+".png")));
   var im=ImageIO.read(new File("ZoomHair"+(398+frame)+".png"));var c=new MapEdge(im);
   var pic=new BufferedImage(W,H,1);
   for(int p=0;p<N;p++){
    int x=p%W,y=p/W;
    int v=im.getRGB(x,y);
    int bg=(v>>>24)<128?0x243249:((v&0xfcfcfc)>>2)+0x171e2a;
    pic.setRGB(x,y,a.edge[p]?(c.edge[p]?0xffffff:0xffab43):(c.edge[p]?0x35efe1:bg));
   }
   ImageIO.write(pic,"png",d.resolve("outline/"+frame+".png").toFile());
   for(int j=0;j<3;j++){
    var r=points.get(frame*17+j+1).split(",",-1);
    int x=(int)Math.round(Double.parseDouble(r[7]));
    if(j==0)part("front",x-28,45,x+16,105,a,b,c);
    else part(j==1?"shortL":"shortR",x-17,90,x+17,128,a,b,c);
   }
   part("longL",-67,194,-30,258,a,b,c);part("longR",30,194,70,258,a,b,c);
   part("backL",-128,156,-68,302,a,b,c);part("backR",70,156,128,302,a,b,c);
   part("crown",-80,1,80,45,a,b,c);
  }
  out.close();
 }
}
