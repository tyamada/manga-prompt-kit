package fresh;
import java.awt.image.*;import java.io.*;import java.nio.file.*;import javax.imageio.*;import static java.lang.Math.*;
class Finish46 extends Skin45{
 static double limit(double a,double n){return min(n,max(-n,a));}
 static int avg(int[] v,int j,double sigma,int step){
 int rgb=0;double total=0;
 for(int y=-step;y<=step;y++)for(int x=-step;x<=step;x++){
 int c=v[j+x+y*W];if((c>>>24)<180)continue;
 double wt=exp(-(x*x+y*y)/(2*sigma*sigma));
 rgb=mix(rgb,c,wt/(total+wt));total+=wt;}
 return rgb;}
 static double[][][] shifts=new double[97][2][500];
 static void guide(File dir)throws Exception{
 var lines=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=0;i<=96;i++){
 var a=new Metrics45.Region(new File(dir,"../v1-turn-r13/hair-art/"+lines.get(i+1).split(",")[2]+"-plain.png"));
 var b=new Metrics45.Region(new File(System.getProperty("prior"),"ZoomHair"+(398+i)+".png"));
 for(int k=0;k<2;k++)for(int y=322;y<=392;y++){
 int delta=k==0?a.left[y]-b.left[y]:a.right[y]-b.right[y];
 shifts[i][k][y]=limit(.54*delta,4.2);}
 }}
 static BufferedImage finish(int i,File dir)throws Exception{
 var layer=make(i,dir);
 var row=Files.readAllLines(dir.toPath().resolve("frames.csv")).get(i+1).split(",");
 var ref=new File(dir,"../v1-turn-r13/hair-art/"+row[2]+"-plain.png");
 var src=new File(System.getProperty("prior"),"ZoomHair"+(398+i)+".png");
 int[] v=ImageIO.read(src).getRGB(0,0,W,500,null,0,W),a=ImageIO.read(ref).getRGB(0,0,W,500,null,0,W);
 boolean[] m=new boolean[v.length],o=m.clone(),pin=m.clone();double[] mask=new double[v.length];
 for(int j=0;j<v.length;j++){m[j]=hair(v[j]);o[j]=hair(a[j]);mask[j]=m[j]?1:0;}
 var sm=blur(mask,2.1);
 for(int y=145;y<430;y++)for(int x=210;x<=570;x++){
 int j=x+y*W;if(!Natural.clear(v[j])||!Natural.clear(a[j]))continue;
 if(flags(m,j)==0||flags(o,j)==0)continue;
 pin[j]=true;
 for(int s:new int[]{1,1-W,1+W}){
 int p=1,q=1;while(p<=9&&!m[j+s*p])p++;while(q<=9&&!m[j-s*q])q++;
 if(p<=9&&q<=9){pin[j+s*p]=pin[j-s*q]=true;break;}
 }}
 var base=new Metrics45.Region(src);
 double strength=sat(min(i,96-i)/4.);
 for(int y=164;y<=455;y++){
 double[] shift=new double[2];
 for(int k=0;k<2;k++){double mass=0;
 for(int di=-2;di<=2;di++)for(int dy=-8;dy<=8;dy++){
 double wt=(3-abs(di))*(9-abs(dy));mass+=wt;shift[k]+=wt*shifts[max(0,min(96,i+di))][k][y+dy];}
 shift[k]/=mass;}
 for(int x=X+5;x<X+w-5;x++){
 int j=y*W+x,c=v[j];if((c>>>24)<224)continue;
 if(pin[j]){
 if(y>=195&&y<=268){
 int soft=0,n=0;
 for(int s=-4;s<=4;s++)for(int u=-4;u<=4;u++){
 int p=j+s*W+u;
 if(m[j]==m[p]&&Natural.clear(c)==Natural.clear(v[p]))soft=mix(soft,v[p],1./++n);}
 if(n>10){int col=mix(c,soft,.54*strength);
 if(hair(0xff000000|col)==m[j]&&Natural.clear(c)==Natural.clear(0xff000000|col))layer.setRGB(x-X,y-Y,0xff000000|col);}
 }
 continue;}
 int rgb=c;double alpha=0;
 if(y<274&&sm[j]>.035&&sm[j]<.98){
 double protect=sat((274-y)/13.);
 boolean brow=(c&255)<=(c>>8&255)+4&&(c>>16&255)<120;
 if(brow)protect*=.23;
 rgb=avg(v,j,1.35,3);alpha=.84*protect;
 if(y>203&&y<262&&m[j]!=o[j]&&sm[j]>.18&&sm[j]<.85){
 int near=0,n=0;
 for(int b=-4;b<=4;b++)for(int d=-4;d<=4;d++){
 int u=j+b*W+d;if(o[j]?m[u]:light(v[u]))near=mix(near,v[u],1./++n);}
 if(n>=18)rgb=mix(rgb,near,.25*protect);}
 }
 if(y>=322&&y<=392){
 int side=abs(x-base.left[y])<abs(x-base.right[y])?0:1;
 double dist=abs(x-(side==0?base.left[y]:base.right[y]));
 double wt=sat((23-dist)/13.)*sat((y-322)/8.)*sat((392-y)/12.);
 if(wt>0){
 double u=-shift[side]*wt;int l=(int)floor(u);
 rgb=mix(v[j+l],v[j+l+1],u-l);
 rgb=mix(rgb,avg(v,j+(int)round(u),1.15,3),.42);
 alpha=wt;}}
 if(y>=346&&abs(x-392)<144){
 double wj=sat((y-346)/23.)*sat((455-y)/12.)*max(sat((abs(x-392)-46)/22.),sat((y-base.jaw[x]-4)/8.)*sat((y-388)/10.));
 if(y>383&&abs(base.jaw[x]-y)<6)wj=0;
 if(wj>0&&flesh(c)&&!light(c)&&((y>390&&y>base.jaw[x]+4)||abs(x-392)>65)){
 int col=0;double n=0;
 for(int t=-7;t<=7;t++)for(int u=-6;u<=6;u++){
 int p=v[j+t*W+u];if(!flesh(p)||light(p))continue;
 double q=exp(-(t*t+u*u)/34.);n+=q;col=mix(col,p,q/n);}
 if(n>15){rgb=mix(rgb,col,.87*wj);alpha=max(alpha,.88*wj);}
 }}
 if(alpha>0){
 int blended=mix(c,rgb,strength*alpha);
 if(y>380&&abs(y-base.jaw[x])<=4)continue;
 if((blended&0xffffff)!=(c&0xffffff))layer.setRGB(x-X,y-Y,0xff000000|blended);
 }
 }}
 return layer;}
 public static void main(String[] args)throws Exception{
 File dir=new File(args[0]);guide(dir);
 for(int i:new int[]{23,48,72,95}){
 var im=ImageIO.read(new File(System.getProperty("prior").replace("-r45","-r44"),"ZoomHair"+(398+i)+".png"));var g=im.createGraphics();g.drawImage(finish(i,dir),X,Y,null);g.dispose();ImageIO.write(im.getSubimage(200,100,380,380),"png",new File("test"+i+".png"));}
 }}
