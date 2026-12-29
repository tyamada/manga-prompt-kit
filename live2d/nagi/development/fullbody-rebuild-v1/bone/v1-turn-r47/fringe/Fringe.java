package fresh;
import java.awt.*;import java.awt.image.*;import java.io.*;import javax.imageio.*;import java.nio.file.*;import java.util.*;import static java.lang.Math.*;
class Fringe extends Study{
 // X anchors on the original at Y=222, in chronological order.
 static int[][] marks={
 {347,380,407,437},{340,371,401,431},{332,364,394,427},{328,360,388,419},{315,344,370,400},
 {303,328,356,384},{286,311,340,368},{278,293,327,355},{274,287,315,346},{263,277,313,348},
 {285,304,329,358},{289,311,341,369},{318,351,375,404},{328,359,388,419},{334,365,398,429},
 {332,364,394,425},{338,371,400,430},{369,401,430,460},{364,395,425,456},{369,401,430,460},
 {361,398,429,459},{376,412,439,468},{396,429,455,482},{424,460,483,511},{433,468,493,519},
 {434,469,495,520},{432,467,491,517},{422,457,480,507},{403,435,461,490},{371,408,435,465},
 {360,393,424,453},{364,393,422,453},{357,390,419,449},{362,398,425,455},{347,380,407,437}};
 static String[] names={"all","leftOuter","leftInner","main","right"};
 static int axis(int[] a,int n,int y){return a[n-1]+(int)round((y-222)*new double[]{0,-.44,-.14,-.22,-.18}[n]);}
 static class Shape{
 boolean[][] m=new boolean[330][780],e=new boolean[330][780];ArrayList<Point> pts=new ArrayList<>();
 Shape(BufferedImage b){
 for(int y=102;y<323;y++)for(int x=153;x<625;x++){int c=b.getRGB(x,y);m[y][x]=(c>>>24)>120&&(c>>16&255)<148&&(c&255)>(c>>16&255)-8;}
 // Reject narrow horizontal brow strokes and regions disconnected from the upper hair.
 boolean[][] linked=new boolean[330][780];int[] todo=new int[330*780];int end=0;
 for(int x=154;x<624;x++)if(m[125][x]){linked[125][x]=true;todo[end++]=125*780+x;}
 for(int y=215;y<284;y++)for(int x=178;x<600;x++)if(m[y][x]){
 boolean up=false,down=false;
 for(int j=-4;j<=4;j++){up|=m[y-7][x+j];down|=m[y+7][x+j];}
 if(!up&&!down)m[y][x]=false;}
 for(int k=0;k<end;k++){int p=todo[k];for(int j:new int[]{780,779,781,778,782}){
 int x=(p+j)%780,y=(p+j)/780;
 if(y>109&&y<=315&&m[y][x]&&!linked[y][x]){todo[end++]=p+j;linked[y][x]=true;}}}
 m=linked;
 for(int y=118;y<=313;y++)for(int x=166;x<610;x++){
 if(!m[y][x]||m[y][x+1]&&m[y][x-1]&&m[y+1][x]&&m[y-1][x])continue;
 boolean ok=false;for(int d=1;d<=10;d++)if(flesh(b.getRGB(x+d,y))||flesh(b.getRGB(x-d,y))||flesh(b.getRGB(x,y+d))||flesh(b.getRGB(x,y-d)))ok=true;
 if(ok){pts.add(new Point(x,y));e[y][x]=true;}}
 }
 // Estimate bulk translation using the central lock, avoiding the eye line.
 int core(int[] a){
 int[] xs=new int[28];int n=0;
 for(int y=229;y<=256;y++){
 int best=999,at=-1;
 for(int x=axis(a,3,y)-52;x<=axis(a,3,y)+42;x++)if(m[y][x]&&!m[y][x-1]){
 int r=x;while(m[y][r])r++;
 if(r-x<17||r-x>75)continue;
 int cost=abs((r+x)/2-axis(a,3,y))*2+abs(r-x-36);
 if(cost<best){best=cost;at=(r+x)/2;}}
 if(at>=0)xs[n++]=at-axis(a,3,y);}
 Arrays.sort(xs,0,n);return n<6?0:xs[n/2];}
 int width(int[] a,int n,int y,int dx){
 int x0=axis(a,n,y)+dx,best=999,w=0;
 for(int x=x0-25;x<=x0+18;x++)if(m[y][x]&&!m[y][x-1]){
 int r=x;while(m[y][r])r++;int width=r-x;
 if(width<2||width>35||abs((x+r)/2-x0)>14)continue;
 if(!inside(a,n,(x+r)/2-dx,y))continue;
 int cost=abs((x+r)/2-x0)*2+max(0,width-20);
 if(cost<best){best=cost;w=width;}}
 return w;}
 int[] section(int[] a,int n,int y,int dx){
 int[] w=new int[7];int cnt=0;
 for(int j=y-3;j<=y+3;j++){int v=width(a,n,j,dx);if(v>0)w[cnt++]=v;}
 Arrays.sort(w,0,cnt);return new int[]{cnt,cnt>=4?w[cnt/2]:0};}
 }
 static boolean inside(int[] a,int n,int x,int y){
 if(n==0)return y>=143&&y<=304&&x>=a[0]-53&&x<=a[3]+48&&(y<265||abs(x-axis(a,3,y))<33);
 if(y<191||y>(n==3?305:279))return false;
 int l=n==1?axis(a,1,y)-19:(axis(a,n-1,y)+axis(a,n,y))/2;
 int r=n==4?axis(a,4,y)+20:(axis(a,n+1,y)+axis(a,n,y))/2;
 return x>=l&&x<r;}
 static double[] distance(Shape from,Shape to,int[] a,int shift,int adjust){
 double[] sum=new double[5];int[] count=new int[5];
 for(Point p:from.pts){
 int x=p.x-shift,y=p.y;if(!inside(a,0,x,y))continue;
 int best=400;for(int v=-19;v<=19;v++)for(int u=-19;u<=19;u++)if(v*v+u*u<best&&to.e[y+v][p.x+adjust+u])best=v*v+u*u;
 for(int j=0;j<5;j++)if(inside(a,j,x,y)){count[j]++;sum[j]+=sqrt(best);}}
 for(int j=0;j<5;j++)sum[j]=count[j]==0?20:sum[j]/count[j];return sum;}
 static double[] error(Shape a,Shape b,int[] anchors,int delta){
 var p=distance(a,b,anchors,0,delta);var q=distance(b,a,anchors,delta,-delta);
 for(int n=0;n<5;n++)p[n]=(p[n]+q[n])/2;return p;}
 public static void main(String[]args)throws Exception{
 Locale.setDefault(Locale.ROOT);var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));var dir=d.resolve("fringe");Files.createDirectories(dir.resolve("views"));
 var ids=new ArrayList<Integer>();for(int i=0;i<97;i++)if(rows.get(i+1).endsWith(",0"))ids.add(i);
 if(ids.size()!=marks.length)throw new Error();
 try(var out=new PrintWriter(dir.resolve("contours.csv").toFile());var fine=new PrintWriter(dir.resolve("locks.csv").toFile())){
 out.print("half,sec,ref,offsetFrames,dx");for(String key:new String[]{"raw","aligned","step"})for(String name:names)out.print(","+key+"_"+name);out.println();
 fine.println("half,sec,ref,offsetFrames,lock,level,artWidth,modelWidth,artRows,modelRows");
 Shape prev=null;
 for(int k=0;k<=192;k++){
 int ii=0;for(int j=1;j<ids.size();j++)if(abs(2*ids.get(j)-k)<abs(2*ids.get(ii)-k))ii=j;
 int id=ids.get(ii);int[] a=marks[ii];var row=rows.get(id+1).split(",");
 var im=read(d.resolve("../v1-turn-r13/hair-art/"+row[2]+"-plain.png").toFile());var live=frame(47,k);
 var u=new Shape(im);var v=new Shape(live);
 int dx=v.core(a)-u.core(a);
 out.printf("%d,%.4f,%s,%.1f,%d",k,k/60.,row[2],id-k*.5,dx);
 var raw=error(u,v,a,0);var align=error(u,v,a,dx);
 for(double[] set:new double[][]{raw,align,prev==null?new double[5]:error(prev,v,a,0)})for(double val:set)out.printf(",%.3f",val);out.println();prev=v;
 var img=new BufferedImage(1362,570,1);var g=img.createGraphics();g.setColor(new Color(0x102337));g.fillRect(0,0,1362,570);
 g.setFont(new Font("Meiryo",1,19));g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 int start=a[2]-119;
 for(int col=0;col<3;col++){
 int x=col*454;
 g.setColor(Color.WHITE);g.drawString(new String[]{"原画  "+row[2]+"   "+row[1]+" 秒",String.format("改訂47   %.3f 秒    %.1f コマ",k/60.,k*.5),"原画（水色）／ 改訂47（赤）"}[col],x+14,30);
 g.drawImage((col==0?im:live).getSubimage(start,129,226,191),x,44,452,382,null);
 if(col==2){g.setColor(new Color(0,0,0,128));g.fillRect(x,44,452,382);for(var shape:new Shape[]{u,v})for(Point p:shape.pts)if(p.x>=start&&p.x<start+226&&p.y>=129&&inside(a,0,p.x,p.y)){
 g.setColor(shape==u?Color.CYAN:u.e[p.y][p.x]?Color.WHITE:new Color(0xff6464));g.fillRect(x+(p.x-start)*2,44+(p.y-129)*2,2,2);}}
 }
 int pos=0;
 for(int n:new int[]{1,2,4}){
 int x=pos++*454;g.setColor(Color.WHITE);g.drawString(n==1?"画面左・外側":n==2?"画面左・内側":"画面右",x+14,457);
 int y0=0;
 for(int y:new int[]{220,254}){
 var l=u.section(a,n,y,0);var r=v.section(a,n,y,dx);
 fine.printf("%d,%.4f,%s,%.1f,%s,%d,%d,%d,%d,%d%n",k,k/60.,row[2],id-k*.5,names[n],y,l[1],r[1],l[0],r[0]);
 g.drawString((y==220?"眉上":"毛先側")+"　"+(l[1]==0?"—":l[1])+" → "+(r[1]==0?"—":r[1])+" px",x+14,487+29*y0++);}
 g.setColor(new Color(0x90e2ce));g.drawString(String.format("輪郭差 %.1f px　位置調整後 %.1f px",raw[n],align[n]),x+14,551);
 }
 g.dispose();ImageIO.write(img,"png",dir.resolve("views/"+k+".png").toFile());
 }}}
}
