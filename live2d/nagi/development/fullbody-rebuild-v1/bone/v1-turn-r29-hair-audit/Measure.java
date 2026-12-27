package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.awt.image.*;
import javax.imageio.*;
public class Measure{
 static final int W=960,H=1260,N=W*H;
 static int[] n={1,-1,W,-W};
 static int r(int c){return c>>16&255;}static int g(int c){return c>>8&255;}static int b(int c){return c&255;}
 static boolean hair(int c){return (c>>>24)>=128&&r(c)<155&&g(c)<155&&b(c)>r(c)+8&&b(c)>g(c)+6;}
 static double Y(int c){return .2126*r(c)+.7152*g(c)+.0722*b(c);}
 static int dif(int a,int c){return Math.max(Math.abs(r(a)-r(c)),Math.max(Math.abs(g(a)-g(c)),Math.abs(b(a)-b(c))));}
 static int[] dist(int[] p,boolean inner){
  int[] a=new int[N];Arrays.fill(a,108);
  for(int i=W+1;i<N-W-1;i++)if(hair(p[i]))for(int k:n)if(inner?hair(p[i+k])&&dif(p[i],p[i+k])>=16:!hair(p[i+k])){a[i]=0;break;}
  for(int i=W+1;i<N-W-1;i++)a[i]=Math.min(a[i],Math.min(3+Math.min(a[i-1],a[i-W]),4+Math.min(a[i-W-1],a[i-W+1])));
  for(int i=N-W-2;i>W;i--)a[i]=Math.min(a[i],Math.min(3+Math.min(a[i+1],a[i+W]),4+Math.min(a[i+W-1],a[i+W+1])));
  return a;
 }
 static String avg(double v,int k){return k>0?String.format(Locale.ROOT,"%.3f",v/k):"";}
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var names=Files.readAllLines(d.resolve("parts.txt"));
 try(var out=new PrintWriter(d.resolve("measure.csv").toFile())){
 out.println("frame,sec,art,part,pixels,fill,nonHairPct,outerN,outerPx,innerN,innerPx,commonN,artY,modelY,dY,dR,dG,dB,rgbMAE,inkPctDiff,lightPctDiff,nearMAE,left,top,right,bottom");
 for(var row:Files.readAllLines(d.resolve("../v1-turn-r29/frames.csv"))){
 if(!row.endsWith(",0"))continue;var f=row.split(",");int t=Integer.parseInt(f[0]),i=t-398;
 var mask=ImageIO.read(d.resolve("mask/"+i+".png").toFile()).getRaster();
 var src=ImageIO.read(new File("art"+t+".png"));var img=ImageIO.read(new File("ZoomHair"+t+".png"));
 int[] a=src.getRGB(0,0,W,H,null,0,W),m=img.getRGB(0,0,W,H,null,0,W);
 var pic=new BufferedImage(W*2,H,1);var pen=pic.createGraphics();pen.setColor(new java.awt.Color(242,246,250));pen.fillRect(0,0,W*2,H);pen.drawImage(src,0,0,null);pen.drawImage(img,W,0,null);pen.dispose();ImageIO.write(pic,"jpg",d.resolve("views/"+i+".jpg").toFile());
 int[] ax=dist(a,false),mx=dist(m,false),ai=dist(a,true),mi=dist(m,true);
 int[][] v=new int[42][24];for(var z:v){z[20]=W;z[21]=H;}
 for(int p=0;p<N;p++){
 int x=p%W,y=p/W,c=mask.getSample(x,y,0),id=c&63;if(id==0)continue;
 int[] z=v[id];z[0]++;z[1]+=c>>6;z[20]=Math.min(z[20],x);z[21]=Math.min(z[21],y);z[22]=Math.max(z[22],x);z[23]=Math.max(z[23],y);
 if(mx[p]==0){z[3]++;z[4]+=ax[p];}
 if(!hair(a[p])){z[2]++;continue;}
 if(!hair(m[p]))continue;
 if(mi[p]==0&&mx[p]>=6){z[5]++;z[6]+=ai[p];}
 if(ax[p]<6||mx[p]<6)continue;
 int u=a[p],w=m[p];z[7]++;z[8]+=r(u);z[9]+=g(u);z[10]+=b(u);z[11]+=r(w);z[12]+=g(w);z[13]+=b(w);
 int err=Math.abs(r(u)-r(w))+Math.abs(g(u)-g(w))+Math.abs(b(u)-b(w));z[14]+=err;
 z[15]+=(Y(w)<40?1:0)-(Y(u)<40?1:0);z[16]+=(Y(w)>90?1:0)-(Y(u)>90?1:0);
 if(x>=6&&x<W-6&&y>=6&&y<H-6)for(int dy=-6;dy<=6;dy+=2)for(int dx=-6;dx<=6;dx+=2){
 if(dx*dx+dy*dy>36)continue;int h=a[p+dy*W+dx];if(hair(h))err=Math.min(err,Math.abs(r(h)-r(w))+Math.abs(g(h)-g(w))+Math.abs(b(h)-b(w)));
 }
 z[17]+=err;
 }
 for(int j=1;j<=41;j++){
 int[] z=v[j];int k=z[7];double l=.2126*z[8]+.7152*z[9]+.0722*z[10],h=.2126*z[11]+.7152*z[12]+.0722*z[13];
 out.println(i+","+f[1]+","+f[2]+","+names.get(j-1)+","+z[0]+","+z[1]+","+avg(z[2]*100.,z[0])+","+z[3]+","+avg(z[4]/9.,z[3])+","+z[5]+","+avg(z[6]/9.,z[5])+","+k+","+avg(l,k)+","+avg(h,k)+","+avg(h-l,k)+","+avg(z[11]-z[8],k)+","+avg(z[12]-z[9],k)+","+avg(z[13]-z[10],k)+","+avg(z[14]/3.,k)+","+avg(z[15]*100.,k)+","+avg(z[16]*100.,k)+","+avg(z[17]/3.,k)+","+(z[0]==0?",,,":z[20]+","+z[21]+","+z[22]+","+z[23]));
 }
 }
 }
 }
}
