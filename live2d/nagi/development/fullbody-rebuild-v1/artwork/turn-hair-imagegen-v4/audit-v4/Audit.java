import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Audit{
 static final int W=468,H=561,N=W*H;
 static String[] dirs={"../../turn-hair-v1/full","../full","../bare","../bangs","../short","../long","../back"};
 static int r(int c){return c>>16&255;}static int g(int c){return c>>8&255;}static int b(int c){return c&255;}
 static boolean hair(int c){return r(c)<185&&g(c)<172&&b(c)>g(c)+9&&b(c)>r(c)+4&&r(c)>=g(c)-12;}
 static boolean skin(int c){return r(c)>155&&r(c)>g(c)+17&&r(c)>b(c)+19;}
 static boolean bow(int c){return b(c)>r(c)+32&&g(c)>r(c)+22&&g(c)<175;}
 static class Box{
 int l=W,t=H,h=-1,d=-1,n;long sx,sy,sr,sg,sb;
 void add(int x,int y,int c){l=min(l,x);t=min(t,y);h=max(h,x);d=max(d,y);n++;sx+=x;sy+=y;sr+=r(c);sg+=g(c);sb+=b(c);}
 double x(){return sx/(double)n;}double y(){return sy/(double)n;}
 String rgb(){return n==0?"none":String.format("#%02x%02x%02x",sr/n,sg/n,sb/n);}
 String info(){return String.format("%.1f,%.1f,%d,%d",x(),y(),h-l+1,d-t+1);}
 }
 static int[] Q=new int[N];
 static ArrayList<Box> components(boolean[] m,int[] a,int limit){
 var list=new ArrayList<Box>();boolean[] seen=new boolean[N];int[] step={1,-1,W,-W};
 for(int i=0;i<N;i++)if(m[i]&&!seen[i]){
 int z=1;Q[0]=i;seen[i]=true;Box v=new Box();
 for(int j=0;j<z;j++){int u=Q[j];v.add(u%W,u/W,a[u]);for(int s:step){int p=u+s;if(p>=0&&p<N&&!seen[p]&&m[p]&&abs(u%W-p%W)<2){seen[p]=true;Q[z++]=p;}}}
 if(z>=limit)list.add(v);else for(int j=0;j<z;j++)m[Q[j]]=false;
 }return list;}
 static class Pic{
 BufferedImage im=new BufferedImage(W,H,1);int[] a;boolean[] m=new boolean[N];Box face=new Box(),neck=new Box(),rib=new Box(),lock=new Box(),L=new Box(),R=new Box();
 Pic(String f,int k)throws Exception{
 var gg=im.createGraphics();gg.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);gg.drawImage(ImageIO.read(new File(f)),0,0,W,H,null);gg.dispose();a=im.getRGB(0,0,W,H,null,0,W);
 boolean[] iris=new boolean[N];
 for(int i=0;i<N;i++){int x=i%W,y=i/W,c=a[i];
 iris[i]=y>=154&&y<=191&&x>115&&x<355&&r(c)>80&&b(c)>133&&b(c)-r(c)>22&&b(c)-g(c)>24&&r(c)<206;
 m[i]=hair(c)&&(y<275||r(c)<149&&g(c)<135)&&(k!=3||y<211)&&(k!=4||y<295)&&(k!=5||y>128)&&(k!=6||y>20);
 if(y>=181&&y<=244&&skin(c))face.add(x,y,c);
 if(y>=270&&y<298&&skin(c))neck.add(x,y,c);
 if(y>=310&&y<=435&&bow(c))rib.add(x,y,c);
 }
 components(m,a,480);
 for(int i=0;i<N;i++)if(m[i])lock.add(i%W,i/W,a[i]);
 var eyes=components(iris,a,10);double best=-1;
 for(Box l:eyes)for(Box rr:eyes){
 double dx=rr.x()-l.x();if(l.d-l.t>24||rr.d-rr.t>24||dx<47||dx>102||l.h-l.l>36||rr.h-rr.l>36)continue;
 double score=min(180,l.n)+min(180,rr.n)-10*abs(l.y()-rr.y())-4*abs(l.y()+rr.y()-347);
 if(score>best){best=score;L=l;R=rr;}
 }
 }
 double mid(){return (L.x()+R.x())/2;}
 }
 static double diff(boolean[] x,boolean[] y,int top,int bot){
 int u=0,d=0;for(int i=top*W;i<bot*W;i++)if(x[i]||y[i]){u++;if(x[i]!=y[i])d++;}return 100.*d/max(u,1);}
 static void draw(Graphics2D g,BufferedImage im,int x,int y,int w,int h){g.drawImage(im,x,y,x+w,y+h,0,0,W,H,null);}
 static String[] keys={"browL","browR","eyeL","eyeR","nose","mouth","earL","earR","jaw","neck","collar","bow","shoulders","head","side","chest"};
 static boolean[] edges(int[] a){
 boolean[] e=new boolean[N];
 for(int i=W+1;i<N-W-1;i++)e[i]=abs(g(a[i-1])-g(a[i+1]))+abs(g(a[i-W])-g(a[i+W]))>49;
 return e;}
 static int[] distances(boolean[] e){
 int[] d=new int[N];for(int i=0;i<N;i++)d[i]=e[i]?0:36;
 for(int i=W+1;i<N-W-1;i++)d[i]=min(d[i],min(min(d[i-1],d[i-W])+3,min(d[i-W-1],d[i-W+1])+4));
 for(int i=N-W-2;i>W;i--)d[i]=min(d[i],min(min(d[i+1],d[i+W])+3,min(d[i+W-1],d[i+W+1])+4));
 return d;}
 static void compare(PrintWriter out,int s,String label,Pic a,Pic b){
 int x=(int)round(a.mid()),l=(int)a.L.x(),r=(int)a.R.x(),y=(int)round((a.L.y()+a.R.y())/2)-3;
 int nose=x+(int)round((x-239)*.44),lip=x+(int)round((x-239)*.18);
 int[][] zones={{l-30,y-37,l+27,y-14},{r-27,y-37,r+30,y-14},{l-28,y-14,l+28,y+11},{r-28,y-14,r+28,y+11},{nose-14,y+13,nose+14,y+42},{lip-19,y+44,lip+19,y+66},{130,154,193,219},{279,154,340,219},{143,221,330,276},{181,269,290,313},{173,284,301,353},{166,337,305,428},{25,315,442,435},{85,0,383,152},{79,130,386,292},{50,292,422,544}};
 var m=edges(a.a);var n=edges(b.a);var d=distances(m);var f=distances(n);
 out.printf("%.2f,%s",s/10.,label);
 for(int[] z:zones){int total=0,count=0;
 for(int j=z[1];j<z[3];j++)for(int i=z[0]+j*W;i<z[2]+j*W;i++){
 if(m[i]){total+=f[i];count++;}if(n[i]){total+=d[i];count++;}}
 out.print(count==0?",":String.format(",%.2f",total/(3.*count)));}
 out.println();}
 static BufferedImage grid=new BufferedImage(9*140,11*100,1);
 public static void main(String[] args)throws Exception{
 Locale.setDefault(Locale.US);new File("check").mkdirs();
 try(var edge=new PrintWriter("edges.csv");var log=new PrintWriter("features.csv");var comp=new PrintWriter("overlap.csv")){
 edge.println("time,test,"+String.join(",",keys));log.println("time,part,eyeLx,eyeLy,irisLw,irisLh,eyeRx,eyeRy,irisRw,irisRh,eyeMid,skinX,skinY,skinW,skinH,neckX,neckY,neckW,neckH,bowX,bowY,bowW,bowH,hairRGB,hairArea,hairX,hairY,hairW,hairH");
 comp.println("time,fullVsGuidePct,overlayVsFullPct,overlayVsGuidePct,missing,extra,skinCovered,skinExtra,guideChangePct,fullChangePct,overlayChangePct,bangsChange,shortChange,longChange,backChange");
 Pic[] first=null,prev=null;boolean[] po=null;
 for(int s=0;s<33;s++){
 String f=String.format("f%03d.png",s*3);Pic[] p=new Pic[7];
 for(int j=0;j<7;j++){Pic a=p[j]=new Pic(dirs[j]+"/"+f,j);
 log.printf("%.2f,%s,%s,%s,%.1f,%s,%s,%s,%s,%d,%s%n",s/10.,j==0?"guide":dirs[j].substring(3),a.L.info(),a.R.info(),a.mid(),a.face.info(),a.neck.info(),a.rib.info(),a.lock.rgb(),a.lock.n,a.lock.n==0?",,,":a.lock.info());}
 boolean[] o=new boolean[N];BufferedImage overlay=new BufferedImage(W,H,1),delta=new BufferedImage(W,H,1);int miss=0,extra=0,cover=0,expose=0;
 int[] order={6,5,4,3};
 for(int i=0;i<N;i++){int c=p[2].a[i];
 for(int k:order)if(p[k].m[i]){c=p[k].a[i];o[i]=true;}
 int d=p[1].a[i],v=(g(d)+480)/3;if(o[i]!=p[1].m[i]){if(o[i]){v=0xe14d39;extra++;if(i/W<275&&skin(d))cover++;}else{v=0x007ba2;miss++;if(i/W<275&&skin(c))expose++;}}else v*=65793;
 overlay.setRGB(i%W,i/W,c);delta.setRGB(i%W,i/W,v);}
 for(int j=1;j<=6;j++){
 compare(edge,s,dirs[j].substring(3),p[0],p[j]);
 if(s>0)compare(edge,s,"prev_"+dirs[j].substring(3),prev[j],p[j]);}
 if(s>0)compare(edge,s,"prev_guide",prev[0],p[0]);
 var row=java.nio.file.Files.readAllLines(java.nio.file.Path.of("../times.csv")).get(s+1).split(",");
 for(int k=4;k<=5;k++){
 Pic src=new Pic("../../../bone/v1-turn-r13/hair-art/"+row[k]+"-plain.png",0);
 compare(edge,s,(k==4?"left_":"right_")+row[k],src,p[1]);}
 comp.printf("%.2f,%.2f,%.2f,%.2f,%d,%d,%d,%d",s/10.,diff(p[0].m,p[1].m,0,H),diff(o,p[1].m,0,H),diff(o,p[0].m,0,H),miss,extra,cover,expose);
 if(s==0)comp.print(",,,,,,,");else for(int j:new int[]{0,1,2,3,4,5,6})comp.printf(",%.2f",j==2?diff(o,po,0,H):diff(p[j].m,prev[j].m,0,H));
 if(s==0)first=p;if(s==32)for(int j=0;j<7;j++)compare(edge,s,"loop_"+(j==0?"guide":dirs[j].substring(3)),first[j],p[j]);comp.println();prev=p;po=o;
 BufferedImage report=new BufferedImage(W*2,H,1);var q=report.createGraphics();q.drawImage(overlay,0,0,null);q.drawImage(delta,W,0,null);q.dispose();ImageIO.write(report,"png",new File("check/"+f));
 var g=grid.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 for(int j=0;j<9;j++){int x=j*140,y=s%11*100;g.drawImage(j==7?overlay:j==8?delta:p[j].im,x,y,x+140,y+100,70,65,398,300,null);if(j<7){g.setColor(Color.GREEN);for(Box eye:new Box[]{p[j].L,p[j].R})g.drawRect(x+(int)((eye.x()-70)*140/328)-2,y+(int)((eye.y()-65)*100/235)-2,4,4);}}
 g.dispose();if(s%11==10)ImageIO.write(grid,"png",new File("grid"+s/11+".png"));
 }}}
}
