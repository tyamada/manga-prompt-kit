import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

// Run from hair-8views-v1/audit with Audit on the classpath
public class Refine extends Audit {
 static File root=new File("../../hair-8views-v3");
 static void save(BufferedImage m,String name)throws Exception{
 File f=new File(root,name+".png");f.getParentFile().mkdirs();ImageIO.write(m,"png",f);}
 static BufferedImage blank(){return new BufferedImage(W,H,2);}
 static int blend(int a,int b,double t){
 int z=0;for(int k=0;k<=24;k+=8)z|=(int)round((a>>>k&255)*(1-t)+(b>>>k&255)*t)<<k;return z;}
 static BufferedImage old(int i,String p)throws Exception{return ImageIO.read(new File("../../hair-8views-v2/"+p+"/"+dirs[i]+".png"));}
 static boolean faceEye(int i,int X,int Y){for(int h:new int[]{0,2})if(abs(X-pt[i][0][h])<14&&abs(Y-pt[i][0][h+1])<9)return true;return false;}
 static int root(int i,int x,int y,int k){
 if(i==4)return k;
 double u=(y-30)/90., arch=sin(PI*min(1,max(0,u)));
 double boundary=switch(i){
 case 0 -> 48+5*arch-5*u;
 case 1 -> 160-20*arch-14*u;
 case 2 -> 186-11*arch-12*u;
 case 3 -> 202+13*arch+18*u;
 case 5 -> 119-12*arch-14*u;
 case 6 -> 107+19*arch+31*u;
 default -> 132+19*arch+30*u;};
 double d=i==0?boundary-abs(x-162):i<=3?x-boundary:boundary-x;
 double edge=99+6*sin((x-120)*.13);
 if(y<edge&&d>0)return 2;
 if(y<edge)return 4;
 if(y<121&&i!=3&&i!=5){
 double cx=i==0?(x<160?119:205):i==1?141:i==2?169:i==6?149:175;
 if(abs(x-cx)<10+.1*(y-100))return 3;
 if(k==3)return d>0?2:4;}
 if(i==1&&x>209&&y>=108&&y<154)return 2;
 if(i==1&&x>=190&&y>=143&&y<219)return x>208-(y-150)*.095?3:4;
 if(i==7&&x<103&&y>=110&&y<180)return x<89-(y-110)*.09&&y<155?2:3;
 if(i==7&&x>=161&&y>=125&&y<193)return x<197-0.08*(y-145)?3:4;
 return k;
 }
 public static void main(String[] args)throws Exception{
 marks();var tests=new PrintWriter(new File(root,"motion.csv"));tests.println("view,dx,newlyUncoveredV2,newlyUncoveredV3,overlapPixels");
 var sheet=ImageIO.read(new File(root,"repair.png"));
 var grid=new BufferedImage(6*260,8*345,1);var gg=page(grid);
 var full=new BufferedImage(6*180,8*512,1);var gf=page(full);
 try(var log=new PrintWriter(new File(root,"verify.csv"))){
 log.println("view,visiblePixelDiff,alphaDiff,headIoU,chestIoU,bangs,side,back,headWhiteMAE,headOver20");
 for(int i=0;i<8;i++){
 var ref=read(i,0);var base=old(i,"bare");var pieces=new BufferedImage[]{null,base,blank(),blank(),blank()};
 int[] count=new int[5];
 var prev=new BufferedImage[]{null,old(i,"bare"),old(i,"layers/bangs"),old(i,"layers/side"),old(i,"layers/back")};
 var clean=new BufferedImage(320,360,2);var cg=clean.createGraphics();
 cg.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 cg.drawImage(sheet,0,0,320,360,418*(i%4),i/4*471,418*(i%4+1),i/4*471+470,null);cg.dispose();
 int[] types=new int[W*H];
 for(int Y=25;Y<480;Y++)for(int X=160;X<480;X++){
 int x=X-160,y=Y-25,z=Y*W+X,r=ref.getRGB(X,Y);
 int k=0;for(int j=2;j<=4;j++)if(prev[j].getRGB(X,Y)>>>24>0)k=j;
 if(k!=0){
 k=root(i,x,y,k);types[z]=k;
 pieces[k].setRGB(X,Y,r);
 if(i==4)for(int j=2;j<=3;j++)pieces[j].setRGB(X,Y,prev[j].getRGB(X,Y));
 }
 if(y>=350)continue;
 int b=base.getRGB(X,Y);
 int u=clean.getRGB(x,y);
 if((u>>8&255)>246&&(u&255)>246&&(u>>16&255)>246)u=0;
 if(k==0){
 if(y<209){
 boolean close=false;
 for(int dy=-4;dy<=4&&!close;dy++)for(int dx=-4;dx<=4;dx++){
 for(int j=2;j<=4;j++)if((prev[j].getRGB(X+dx,Y+dy)>>>24)>100){close=true;break;}}
 if(y>=96&&y<138&&i!=4&&i!=3&&i!=5&&((r>>>24)>190)){
 for(int h:new int[]{0,2})if(pt[i][0][h]>0&&abs(X-pt[i][0][h])<=16&&abs(Y-pt[i][0][h+1])<=10){
 if(!close||!skin(r)&&!dark(r))u=blend(u,r,max(0,min(1,(1.1-hypot((X-pt[i][0][h])/16.,(Y-pt[i][0][h+1])/10.))*4)));
 }}
 if(close&&y>52&&y<184){
 int m=0;
 for(int rad=1;rad<=3&&m==0;rad++)for(int j=4;j>=2;j--)for(int dy=-rad;dy<=rad;dy++)for(int dx=-rad;dx<=rad;dx++)
 if(prev[j].getRGB(X+dx,Y+dy)>>>24>0)m=j;
 if(m>0&&(r>>>24)>0){
 if(y<117&&i!=4&&i!=3&&i!=5)m=2;
 if(faceEye(i,X,Y)&&y>113&&!dark(r)&&!skin(r))u=r;
 else if(!skin(r)||abs((r>>8&255)-(u>>8&255))>10)pieces[m].setRGB(X,Y,r);}
 base.setRGB(X,Y,u);continue;}
 if(y<208){
 for(int h:new int[]{0,2,6,8}){
 int[] p=pt[i][0];if(p[h]==0)continue;
 double d=hypot((X-p[h])/(h<4?14.:10.),(Y-p[h+1])/(h<4?8.:6.));
 if(d<1.2&&(r>>>24)>200&&(u>>>24)>200)u=blend(u,r,min(1,(1.2-d)*2.5));}

 if(y>=95&&y<=116&&skin(u)&&skin(r)&&abs((r>>8&255)-(u>>8&255))<28)u=blend(u,r,.35*sin(PI*(y-95)/21.));
 if(y>195&&((u>>>24)>180)&&((r>>>24)>180))u=blend(u,r,(y-195)/13.);
 if(y>152&&skin(u)&&skin(r)&&i!=3&&i!=5)u=blend(u,r,.58*min(1.,(y-152)/12.));
 base.setRGB(X,Y,u);continue;}
 }
 base.setRGB(X,Y,r);continue;}
 if((r>>>24)<191)continue;
 if(y>205&&y<348&&i!=3&&i!=4&&i!=5&&(u>>>24)>245&&(b>>>24)>245&&(u>>8&255)>135&&(b>>8&255)>125)u=blend(u,b,.92);
 if(y>=290)u=blend(u,b,(y-290)/60.);
 base.setRGB(X,Y,u);
 }
 // Grow the underlying locks into neighbours along a curved seam.
 for(int Y=100;Y<150;Y++)for(int X=215;X<410;X++){
 int x=X-160,y=Y-25;
 if(i==4||i==3||i==5)continue;
 double cx=i==0?(x<160?119:205):i==1?141:i==2?169:i==6?149:175;
 if(types[Y*W+X]==3&&y<95+.14*(x-cx)*(x-cx)){
 int m=i==0?abs(x-162)<48?2:4:i<=3?x>cx?2:4:x<cx?2:4;
 pieces[m].setRGB(X,Y,ref.getRGB(X,Y));pieces[3].setRGB(X,Y,0);types[Y*W+X]=m;}
 }
 if(i==7||i==1){
 for(int y=104;y<159;y++)for(int x=55;x<245;x++){
 if(i==7?x>=103:x<=205)continue;
 int X=x+160,Y=y+25;
 if(types[Y*W+X]==0)continue;
 int m=(i==7?x<90+(149-y)*.36:x>217-(148-y)*.23)||y<130?2:3;
 int c=ref.getRGB(X,Y);pieces[types[Y*W+X]].setRGB(X,Y,0);
 pieces[m].setRGB(X,Y,c);types[Y*W+X]=m;
 }}
 // Keep skin and ear outlines anchored when the side lock moves.
 for(int Y=111;Y<254;Y++)for(int X=211;X<430;X++){
 int c=pieces[3].getRGB(X,Y);if((c>>>24)==0||i==4)continue;
 int x=X-160,y=Y-25;
 boolean ear=false;
 for(int h:new int[]{10,12})if(hypot((X-pt[i][0][h])/13.,(Y-pt[i][0][h+1])/19.)<1)ear=true;
 if(!dark(c)&&((c>>16&255)>(c&255)+3||ear||y>150&&(c>>8&255)>149)){
 pieces[3].setRGB(X,Y,0);types[Y*W+X]=0;
 pieces[4].setRGB(X,Y,c);
 }
 if(i==7&&x<88&&y<160&&types[Y*W+X]==3){
 pieces[2].setRGB(X,Y,c);pieces[3].setRGB(X,Y,0);types[Y*W+X]=2;}
 }
 int[] priority=i>=3&&i<=5?new int[]{0,0,1,2,3}:new int[]{0,0,3,2,1};
 int overlap=0;
 for(int Y=50;Y<390;Y++)for(int X=180;X<460;X++){
 int z=Y*W+X,k=types[z],x=X-160,y=Y-25;
 if(k==0||(ref.getRGB(X,Y)>>>24)<248)continue;
 for(int j=2;j<=4;j++)if(priority[j]<priority[k]){
 int radius=y<128?9:7;
 if(j==3&&y<125){
 double cx=switch(i){case 0->x<160?119:205;case 1->141;case 2->169;case 3->216;case 5->110;case 6->149;default->173;};
 if(abs(x-cx)>11||y<86+.16*(x-cx)*(x-cx))continue;
 }
 boolean hit=false;
 for(int t=-radius;t<=radius&&!hit;t++)for(int s=-radius;s<=radius;s++)
 if(s*s+t*t<=radius*radius&&types[z+t*W+s]==j){hit=true;break;}
 if(j==3&&i==1&&x>199&&y<150)continue;
 if(hit&&dark(ref.getRGB(X,Y))&&!(j==3&&y<123&&i==7&&x<130)){pieces[j].setRGB(X,Y,ref.getRGB(X,Y));overlap++;}
 }}
 for(int Y=108;Y<292;Y++)for(int X=220;X<430;X++){
 if(i==4||types[Y*W+X]!=3||!dark(ref.getRGB(X,Y))||pieces[4].getRGB(X,Y)>>>24>160)continue;
 boolean margin=false;
 for(int s:new int[]{-5,5})if(dark(pieces[4].getRGB(X+s,Y)))margin=true;
 if(margin&&(base.getRGB(X,Y)>>>24)<110){pieces[4].setRGB(X,Y,ref.getRGB(X,Y));overlap++;}
 }
 if(i==5||i==3)for(int y=123;y<190;y++)for(int x=227;x<407;x++){
 if(types[y*W+x]==3&&dark(ref.getRGB(x,y))&&pieces[2].getRGB(x,y)>>>24<100&&
 ((base.getRGB(x,y)>>>24)<130||i==5&&y<167&&x>263)&&pieces[4].getRGB(x,y)>>>24<100){
 pieces[2].setRGB(x,y,ref.getRGB(x,y));overlap++;}
 }
 var out=blank();save(base,"bare/"+dirs[i]);
 int[] order=i>=3&&i<=5?new int[]{1,2,3,4}:new int[]{1,4,3,2};
 for(int k:order){
 var p=pieces[k];if(k>1)save(p,"layers/"+layers[k]+"/"+dirs[i]);
 p=ImageIO.read(new File(root,(k==1?"":"layers/")+layers[k]+"/"+dirs[i]+".png"));var painter=out.createGraphics();if(k==1)painter.setComposite(AlphaComposite.Src);painter.drawImage(p,0,0,null);painter.dispose();}
 for(int k=2;k<=4;k++){count[k]=0;for(int y=0;y<H;y++)for(int x=0;x<W;x++)if((pieces[k].getRGB(x,y)>>>24)>0)count[k]++;}
 var test=new BufferedImage(960,600,1);var gt=page(test);
 for(int variant=0;variant<2;variant++){
 var pp=variant==0?prev:pieces;
 for(int dx:new int[]{-4,0,4}){
 var shifted=blank();var gs=shifted.createGraphics();
 for(int part:order)gs.drawImage(pp[part],part==3?dx:0,0,null);
 gs.dispose();
 int s=(dx/4+1)*320,t=variant*300;
 gt.drawImage(shifted,s,t,s+320,t+300,160,40,480,340,null);
 }}
 for(int dx:new int[]{-4,4}){
 tests.print(dirs[i]+","+dx);
 for(var pp:new BufferedImage[][]{prev,pieces}){
 int missing=0;
 for(int y=65;y<340;y++)for(int x=200;x<440;x++){
 if((pp[3].getRGB(x,y)>>>24)<190||(pp[3].getRGB(x-dx,y)>>>24)>100)continue;
 if((pp[4].getRGB(x,y)>>>24)<100&&(pp[2].getRGB(x,y)>>>24)<100&&dark(ref.getRGB(x,y)))missing++;
 }tests.print(","+missing);}
 tests.println(","+overlap);}
 gt.dispose();save(test,"motion/"+dirs[i]);
 var panel=new BufferedImage(960,360,1);var gp=page(panel);
 gp.setColor(Color.WHITE);gp.fillRect(0,0,960,360);
 gp.drawImage(ref,0,0,320,360,160,30,480,390,null);
 gp.drawImage(out,320,0,640,360,160,30,480,390,null);
 for(int y=0;y<360;y++)for(int x=0;x<320;x++){
 int a=panel.getRGB(x,y),b=panel.getRGB(x+320,y),e=0;
 for(int k=0;k<24;k+=8)e|=min(255,4*abs((a>>k&255)-(b>>k&255)))<<k;
 panel.setRGB(x+640,y,e);}
 gp.dispose();save(panel,"compare/"+dirs[i]);
 int diff=0,alpha=0,large=0;long total=0;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 int a=out.getRGB(x,y),b=ref.getRGB(x,y);
 if((a>>>24)!=(b>>>24))alpha++;
 if(a!=b&&((a|b)>>>24)>0)diff++;
 if(y>=30&&y<210&&x>=220&&x<420){
 int maxDelta=0;
 for(int k=0;k<24;k+=8){
 int d=abs((255-(a>>k&255))*(a>>>24)-(255-(b>>k&255))*(b>>>24));
 total+=d;maxDelta=max(d,maxDelta);}
 if(maxDelta>20*255)large++;
 }}
 var ma=mask(ref,i,0);var mb=mask(out,i,0);
 log.print(dirs[i]+","+diff+","+alpha);
 for(int[] range:new int[][]{{30,210},{210,360}}){int inter=0,union=0;
 for(int z=range[0]*W;z<range[1]*W;z++){if(ma[z]||mb[z])union++;if(ma[z]&&mb[z])inter++;}
 log.print(","+100.*inter/union);}
 log.println(","+count[2]+","+count[3]+","+count[4]+","+total/(255.*36000*3)+","+large);
 save(out,"stack/"+dirs[i]);
 for(int k=0;k<6;k++){
 var m=k==0?ref:k==5?out:blank();
 if(k>0&&k<5){var g=m.createGraphics();g.setComposite(AlphaComposite.Src);g.drawImage(base,0,0,null);g.setComposite(AlphaComposite.SrcOver);if(k>1)g.drawImage(pieces[k],0,0,null);g.dispose();if(k>1)save(m,layers[k]+"/"+dirs[i]);for(int y=480;y<H;y++)for(int x=0;x<W;x++)if(m.getRGB(x,y)!=ref.getRGB(x,y))throw new AssertionError("body");}
 int a=k*260,b=i*345;
 gg.drawImage(m,a,b,a+260,b+345,190,43,450,388,null);
 gf.drawImage(m,k*180,i*512,k*180+180,i*512+512,140,0,500,1024,null);}
 }}
 tests.close();save(grid,"heads");save(full,"bodies");
 }
}
