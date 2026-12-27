import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

// Run from hair-8views-v1/audit with Audit on the classpath
public class Locks extends Audit {
 static File root=new File("../../hair-8views-v6");
 static void save(BufferedImage m,String name)throws Exception{
 File f=new File(root,name+".png");f.getParentFile().mkdirs();ImageIO.write(m,"png",f);}
 static BufferedImage blank(){return new BufferedImage(W,H,2);}
 static int blend(int a,int b,double t){
 int z=0;for(int k=0;k<=24;k+=8)z|=(int)round((a>>>k&255)*(1-t)+(b>>>k&255)*t)<<k;return z;}
 static BufferedImage old(int i,String p)throws Exception{return ImageIO.read(new File("../../hair-8views-v5/"+p+"/"+dirs[i]+".png"));}
 static boolean opaque(int c){return (c>>>24)>180;}
 static boolean covered(BufferedImage[] p,int x,int y){return (p[2].getRGB(x,y)>>>24)>=100||(p[4].getRGB(x,y)>>>24)>=100;}
 static boolean seam(BufferedImage ref,int x,int y,int dx){
 for(int k=1;k<=6;k++)if(!dark(ref.getRGB(x+dx*k,y)))return false;
 return true;}
 static BufferedImage tile(BufferedImage src,int i){
 var o=new BufferedImage(320,360,2);var g=o.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 g.drawImage(src,0,0,320,360,418*(i%4),i/4*471,418*(i%4+1),i/4*471+470,null);g.dispose();return o;}
 static double radial(int x,int y,int cx,int cy,int rx,int ry){
 return min(1,max(0,(1-hypot((x-cx)/(double)rx,(y-cy)/(double)ry))*5));}
 static double mae(BufferedImage a,BufferedImage b,int[] box){
 long v=0;for(int y=box[1];y<box[3];y++)for(int x=box[0];x<box[2];x++){
 int c=a.getRGB(x,y),d=b.getRGB(x,y);
 for(int k=0;k<24;k+=8)v+=abs((255-(c>>k&255))*(c>>>24)-(255-(d>>k&255))*(d>>>24));}
 return v/(765.*(box[2]-box[0])*(box[3]-box[1]));}
 public static void main(String[] args)throws Exception{
 marks();var positions=new PrintWriter(new File(root,"points.csv"));positions.println("angle,version,dx,x,y");var fine=new PrintWriter(new File(root,"fine.csv"));fine.println("view,dx,bracketV5,bracketV6,clearAlphaV5,clearAlphaV6");var rois=new PrintWriter(new File(root,"regions.csv"));rois.println("view,region,x0,y0,x1,y1,maeV5,maeV6");var tests=new PrintWriter(new File(root,"motion.csv"));tests.println("view,dx,totalV5,seamV5,skinV5,otherV5,clearV5,totalV6,seamV6,skinV6,otherV6,clearV6,addedUnderlap");
 var sheet=ImageIO.read(new File(root,"guide.png"));
 var grid=new BufferedImage(6*260,8*345,1);var gg=page(grid);
 var full=new BufferedImage(6*180,8*512,1);var gf=page(full);
 try(var log=new PrintWriter(new File(root,"verify.csv"))){
 log.println("view,visiblePixelDiff,alphaDiff,headIoU,chestIoU,bangs,side,back,headWhiteMAE,headOver20");
 for(int i=0;i<8;i++){
 var ref=read(i,0);var base=old(i,"bare");var pieces=new BufferedImage[]{null,base,blank(),blank(),blank()};
 int[] count=new int[5];
 var prev=new BufferedImage[]{null,old(i,"bare"),old(i,"layers/bangs"),old(i,"layers/side"),old(i,"layers/back")};

 for(int k=2;k<=4;k++)pieces[k]=old(i,"layers/"+layers[k]);
 int overlap=0;

 var guide=tile(sheet,i);
  // Extend the tucked edge where several nearby strands meet.
 if(i!=4)for(int y=105;y<368;y++)for(int x=209;x<431;x++){
 int c=prev[3].getRGB(x,y),r=ref.getRGB(x,y);
 if(!dark(r)||!dark(c)||(r>>>24)<232||covered(prev,x,y))continue;
 double near=10;
 int fixed=0;
 for(int dy=-5;dy<=5;dy++)for(int dx=-5;dx<=5;dx++){
 if(!dark(prev[4].getRGB(x+dx,y+dy))&&!dark(prev[2].getRGB(x+dx,y+dy)))continue;
 double dist=hypot(dx,dy);near=min(near,dist);if(dist<4)fixed++;}
 double w=min(1,max(0,(5.4-near)/3.))*min(1,fixed/6.);
 int g=guide.getRGB(x-160,y-25);
 if(dark(g))w*=.92;
 if(i==3&&x>=374&&x<399&&y>=235&&y<297){
 double axis=384+.52*(y-256);
 w=max(w,min(1,max(0,(6-abs(x-axis))/2.5))*min(1,min(y-235,297-y)/16.));}
 if(w>.05){
 int a=(int)round(min(1,w)*245);
 if(a>(prev[4].getRGB(x,y)>>>24)){pieces[4].setRGB(x,y,(r&0xffffff)|(a<<24));overlap++;}
 }
 }

 // A tapered internal backing along split locks, preserving the outside edges and the tips.
 if(i!=4)for(int y=120;y<=355;y++)for(int x=200;x<440;x++){
 int r=ref.getRGB(x,y),s=prev[3].getRGB(x,y);
 if(!dark(s)||!dark(r)||covered(prev,x,y)||(r>>>24)<246)continue;
 int a=0,b=0;
 while(a<13&&dark(ref.getRGB(x-a-1,y)))a++;
 while(b<13&&dark(ref.getRGB(x+b+1,y)))b++;
 int reach=0;
 for(int d:new int[]{-1,1}){
 int e=d<0?a:b;
 if(e>=5)continue;
 for(int j=e+2;j<=e+7;j++){
 int xx=x+d*j;
 if(dark(ref.getRGB(xx,y))&&(dark(prev[3].getRGB(xx,y))||covered(prev,xx,y))){reach=max(reach,8-(j-e));break;}
 }}
 double strength=min(1,reach/4.)*min(1,(min(a,b)+.7)/1.2);
 if(y<182&&i!=3&&i!=5){
 int m=guide.getRGB(x-160,y-25);
 if(dark(m)&&a+b>=4)strength=max(strength,min(1,(min(a,b)+.4)*.58));
 }
 if(y>315)strength*=max(0,min(1,(348-y)/16.));
 if(y>=180&&y<288&&(i==2||i==6)&&a+b>=6)strength=max(strength,min(1.,(min(a,b)+.4)*.33));
 int alpha=(int)round(207*strength);
 if(alpha>(pieces[4].getRGB(x,y)>>>24)){pieces[4].setRGB(x,y,(r&0xffffff)|(alpha<<24));overlap++;}
 }
 // Assign warm antialiased edge ink to the same moving component as the cool strand.
 for(int y=139;y<188;y++)for(int x=251;x<=380;x++){
 boolean cheek=switch(i){
 case 6->y>=148&&x>=287&&x<=min(318,320-(y-148)*.23);
 case 7->y>=146&&x>=317&&x<344-(y-146)*.24;
 case 2->y>=150&&y<=174&&x>=335&&x<349;
 case 1->y>=151&&y<183&&x>=308&&x<=319;
 case 0->y>=151&&y<174&&(x>=284&&x<=292||x>=355&&x<=363);
 default->false;};
 if(!cheek)continue;
 int b=base.getRGB(x,y),r=ref.getRGB(x,y);
 if(!skin(b)||i==7&&x<324&&y<158)continue;
 int green=r>>8&255;
 boolean ink=green<153&&opaque(r);
 boolean neighbor=false;
 for(int d=-5;d<=5;d++)for(int t=-4;t<=4;t++)if(d*d+t*t<=24&&dark(prev[3].getRGB(x+d,y+t)))neighbor=true;
 if(!neighbor)continue;
 if(ink){
 pieces[3].setRGB(x,y,r);
 double rootFade=max(0,min(1,(159-y)/10.));
 int a=(int)(240*rootFade);
 pieces[4].setRGB(x,y,(a<<24)|(r&0xffffff));
 if(opaque(pieces[2].getRGB(x,y))&&y>=152)pieces[2].setRGB(x,y,0);
 }else if(skin(r)&&opaque(prev[4].getRGB(x,y))){
 base.setRGB(x,y,r);pieces[4].setRGB(x,y,0);}
 }
 // Reuse visible skin where the lower contour was originally on the rear layer.
 for(int y=129;y<191;y++)for(int x=237;x<390;x++){
 int r=ref.getRGB(x,y);
 if(!covered(pieces,x,y)&&skin(r)&&skin(base.getRGB(x,y))&&!opaque(pieces[3].getRGB(x,y))&&skin(prev[1].getRGB(x,y))){
 if(abs((base.getRGB(x,y)>>8&255)-(r>>8&255))<=14)base.setRGB(x,y,r);}
 }
 var out=blank();save(base,"bare/"+dirs[i]);
 int[] order=i>=3&&i<=5?new int[]{1,2,3,4}:new int[]{1,4,3,2};
 for(int k:order){
 var p=pieces[k];if(k>1)save(p,"layers/"+layers[k]+"/"+dirs[i]);
 p=ImageIO.read(new File(root,(k==1?"":"layers/")+layers[k]+"/"+dirs[i]+".png"));pieces[k]=p;var painter=out.createGraphics();if(k==1)painter.setComposite(AlphaComposite.Src);painter.drawImage(p,0,0,null);painter.dispose();}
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
 for(int dx:new int[]{-4,-3,-2,-1,1,2,3,4}){
 tests.print(dirs[i]+","+dx);
 int[] F=new int[4];int idx=0;
 for(var pp:new BufferedImage[][]{prev,pieces}){
 int missing=0,gaps=0,skinN=0,cloth=0,clear=0;
 for(int y=65;y<340;y++)for(int x=200;x<440;x++){
 if((pp[3].getRGB(x,y)>>>24)<190||(pp[3].getRGB(x-dx,y)>>>24)>100)continue;
 if((pp[4].getRGB(x,y)>>>24)<100&&(pp[2].getRGB(x,y)>>>24)<100&&dark(ref.getRGB(x,y))){missing++;
 boolean bracket=false;
 for(int slope=-1;slope<=1;slope++){
 boolean left=false,right=false;
 for(int d=1;d<=3;d++){
 left|=dark(pp[3].getRGB(x-d-dx,y-d*slope))||dark(pp[4].getRGB(x-d,y-d*slope))||dark(pp[2].getRGB(x-d,y-d*slope));
 right|=dark(pp[3].getRGB(x+d-dx,y+d*slope))||dark(pp[4].getRGB(x+d,y+d*slope))||dark(pp[2].getRGB(x+d,y+d*slope));}
 bracket|=left&&right;}
 if(bracket){F[idx]++;positions.println(dirs[i]+","+(5+idx)+","+dx+","+x+","+y); }
 if(!opaque(pp[1].getRGB(x,y)))F[idx+2]++;
 if(seam(ref,x,y,dx<0?1:-1))gaps++;else if(skin(pp[1].getRGB(x,y)))skinN++;else if(opaque(pp[1].getRGB(x,y)))cloth++;else clear++;}
 }idx++;tests.print(","+missing+","+gaps+","+skinN+","+cloth+","+clear);}
 fine.println(dirs[i]+","+dx+","+F[0]+","+F[1]+","+F[2]+","+F[3]);tests.println(","+overlap);}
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
 var prior=old(i,"stack");
 if(i==6||i==7){
 int[][] boxes=i==6?new int[][]{{262,132,296,159},{308,151,339,185}}:new int[][]{{255,128,328,162},{277,201,351,245}};
 int idx=0;for(int[] box:boxes)rois.println(dirs[i]+","+(idx++==0?"eyes":i==6?"ear":"collar")+","+box[0]+","+box[1]+","+box[2]+","+box[3]+","+mae(ref,prior,box)+","+mae(ref,out,box));
 }
 for(int k=0;k<6;k++){
 var m=k==0?ref:k==5?out:blank();
 if(k>0&&k<5){var g=m.createGraphics();g.setComposite(AlphaComposite.Src);g.drawImage(base,0,0,null);g.setComposite(AlphaComposite.SrcOver);if(k>1)g.drawImage(pieces[k],0,0,null);g.dispose();if(k>1)save(m,layers[k]+"/"+dirs[i]);for(int y=480;y<H;y++)for(int x=0;x<W;x++)if(m.getRGB(x,y)!=ref.getRGB(x,y))throw new AssertionError("body");}
 int a=k*260,b=i*345;
 gg.drawImage(m,a,b,a+260,b+345,190,43,450,388,null);
 gf.drawImage(m,k*180,i*512,k*180+180,i*512+512,140,0,500,1024,null);}
 }}
 positions.close();fine.close();tests.close();rois.close();save(grid,"heads");save(full,"bodies");
 }
}
