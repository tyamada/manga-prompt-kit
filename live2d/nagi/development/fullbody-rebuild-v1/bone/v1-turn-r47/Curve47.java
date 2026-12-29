package fresh;
import java.io.*;
import java.nio.file.*;
import java.awt.image.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Curve47 extends Finish46 {
 static double[][] line=new double[97][W],shift=new double[97][W];
 static int[][] base=new int[97][],art=new int[97][];
 static boolean[][] keep=new boolean[97][W*500];
 static int[] ys={146,340,395,462};
 static int[] read(File f)throws Exception{return ImageIO.read(f).getRGB(0,0,W,500,null,0,W);}
 static void init(File dir)throws Exception{
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 String prior=System.getProperty("prior");
 for(int t=0;t<=96;t++){
 int[] v=base[t]=read(new File(prior,"ZoomHair"+(398+t)+".png"));
 art[t]=read(new File(dir,"../v1-turn-r13/hair-art/"+rows.get(t+1).split(",")[2]+"-plain.png"));
 for(int x=X;x<X+w;x++){
 double peak=48;
 for(int y=385;y<454;y++){
 int j=y*W+x;if(!light(v[j-6*W])||!flesh(v[j+6*W]))continue;
 double val=Check46.l(v[j-6*W])-Check46.l(v[j]);
 if(val>peak){line[t][x]=y;peak=val;}
 }}
 }
 // Respect openings that exist only halfway through a frame interval.
 for(int i=0;i<96;i++){
 int id=0;
 for(int z=0;z<=96;z++)if(rows.get(z+1).endsWith(",0")&&abs(z-i-.5)<abs(id-i-.5))id=z;
 int[] mid=read(new File("mid46_"+i+".png"));
 boolean[] a=new boolean[mid.length],b=a.clone();
 for(int j=0;j<a.length;j++){a[j]=hair(art[id][j]);b[j]=hair(mid[j]);}
 for(int y=137;y<398;y++)for(int x=209;x<571;x++){
 int j=y*W+x;
 if(!Natural.clear(mid[j])||!Natural.clear(art[id][j])||flags(a,j)==0||flags(b,j)==0)continue;
 for(int u=-3;u<=3;u++)for(int v=-3;v<=3;v++)keep[i][j+u+W*v]=keep[i+1][j+u+W*v]=true;
 for(int d:new int[]{1,1+W,1-W})for(int k:new int[]{-d,d})
 for(int u=1;u<=9;u++)if(b[j+u*k]){
 int p=j+u*k;
 for(int l=-3;l<=3;l++)for(int r=-3;r<=3;r++)keep[i][p+l+r*W]=keep[i+1][p+l+r*W]=true;
 break;}
 }}
 // Smooth vertices along the cheek and across neighbouring poses.
 for(int t=1;t<96;t++)for(int x=X;x<X+w;x++){
 double n=0,s=0;
 for(int u=x-8;u<=x+8;u++){
 double c=line[t][u],a=line[t-1][u],b=line[t+1][u];
 if(c<395||a<390||b<390)continue;
 double wt=9-abs(u-x);
 n+=wt;s+=wt*limit((a+b-2*c)*.26,4.5);}
 shift[t][x]=s/max(30,n);
 }
 System.setProperty("prior",prior.replace("-r46","-r45"));guide(dir);
 }
 static double move(int t,int i,int x,int y){
 int other=t+Integer.signum(i-2);
 double n=0,s=0;
 for(int u=x-9;u<=x+9;u++){
 double a=line[t][u],b=line[other][u];
 if(a<392||b<392||abs(b-a)>21)continue;
 double wt=(10-abs(u-x))*sat((min(a,b)-392)/10.);
 n+=wt;s+=wt*(b-a+shift[other][u]-shift[t][u]);}
 return sat((y-340)/55.)*(shift[t][x]+.5*s/max(38,n));
 }
 static BufferedImage layer(int t,File dir)throws Exception{
 var im=finish(t,dir);int[] v=base[t],a=art[t];
 boolean[] m=new boolean[v.length],o=m.clone(),lock=m.clone();
 for(int j=0;j<m.length;j++){m[j]=hair(v[j]);o[j]=hair(a[j]);}
 for(int y=150;y<427;y++)for(int x=212;x<570;x++){
 int j=x+y*W;if(!Natural.clear(v[j])||!Natural.clear(a[j])||flags(m,j)==0||flags(o,j)==0)continue;
 lock[j]=true;
 for(int s:new int[]{1,W+1,1-W})for(int k:new int[]{s,-s})
 for(int u=1;u<=9;u++)if(m[j+u*k]){lock[j+u*k]=true;break;}
 }
 double[] density=new double[v.length],goal=density.clone(),pin=density.clone();
 for(int j=0;j<v.length;j++){
 density[j]=m[j]?1:0;
 for(int k=-1;k<=1;k++){
 int p=art[t+k][j];goal[j]+=(2-abs(k))*.25*(hair(p)?1:light(p)?0:density[j]);}
 if(keep[t][j])lock[j]=true;
 if(lock[j])pin[j]=1;
 }
 density=blur(density,4.5);goal=blur(goal,4.5);pin=blur(pin,2.6);
 double[] flow=new double[v.length],vertical=flow.clone();
 for(int y=149;y<375;y++)for(int x=224;x<557;x++){
 int j=y*W+x;
 double gx=(density[j+2]-density[j-2])*.25,gy=(density[j+2*W]-density[j-2*W])*.25;
 double f=(goal[j]-density[j])/(.0025+gx*gx+gy*gy);
 flow[j]=limit(f*gx,6);vertical[j]=limit(f*gy,4);
 }
 flow=blur(flow,3.3);vertical=blur(vertical,3.3);
 for(int y=Y+3;y<Y+h-2;y++)for(int x=X+3;x<X+w-3;x++){
 int j=y*W+x,c=v[j];
 if((c>>>24)<250||lock[j])continue;
 // Join the separated fringe above the screen-right brow; taper into the existing tip.
 if(t>=10&&t<=17&&y>=193&&y<=241&&x>375&&x<440){
 double gain=sat((t-10)/3.)*sat((17-t)/2.);
 double centre=400+(t-14)*2.4+(233-y)*.26;
 double coverage=sat((6.8-abs(x-centre))/2.2)*sat((241-y)/7.)*sat((y-193)/9.)*gain;
 if(coverage>0&&light(c)&&hair(v[j-19*W])){
 im.setRGB(x-X,y-Y,0xff000000|mix(c,v[j-19*W],coverage));continue;}
 }
 if(y>367){
 double wt=sat((23-abs(y-line[t][x]))/7.)*sat((line[t][x]-391)/9.)*sat((460-y)/5.);
 if(wt>0){
 int p=im.getRGB(x-X,y-Y);
 im.setRGB(x-X,y-Y,((int)max(p>>>24,round(255*wt))<<24)|(c&0xffffff));}
 continue;}
 double dx=abs(x-390);
 boolean bang=y<272&&dx<123;
 double strength=sat(min(t,96-t)/4.);
 if(bang)strength*=sat((y-165)/18.)*sat((270-y)/14.)*sat((123-dx)/14.);
 else strength*=sat((dx-86)/22.)*sat((153-dx)/12.)*sat((y-207)/28.)*sat((368-y)/25.);
 if(strength==0)continue;
 if(!bang){
 // Taper outward before reaching the visible ear.
 strength*=sat((139-dx)/20.)*sat((y-242)/16.);
 }
 if(y>253&&y<318)strength*=sat((dx-102)/16.);
 if(y>238&&y<=253)strength*=max(sat((253-y)/15.),sat((dx-102)/16.));
 strength*=sat(min(x-X,X+w-x)/14.)*sat(1-5*pin[j]);
 if(strength<.01)continue;
 double u=flow[j]*strength,r=vertical[j]*strength;
 if(abs(u)+abs(r)<.05)continue;
 int l=(int)floor(u),b=(int)floor(r),q=j+l+b*W;
 int rgb=mix(mix(v[q],v[q+1],u-l),mix(v[q+W],v[q+W+1],u-l),r-b);
 im.setRGB(x-X,y-Y,0xff000000|rgb);
 }
 return im;
 }
}
