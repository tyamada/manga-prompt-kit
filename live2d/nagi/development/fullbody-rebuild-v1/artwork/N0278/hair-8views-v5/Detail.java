import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

// Run from hair-8views-v1/audit with Audit on the classpath
public class Detail extends Audit {
 static File root=new File("../../hair-8views-v5");
 static void save(BufferedImage m,String name)throws Exception{
 File f=new File(root,name+".png");f.getParentFile().mkdirs();ImageIO.write(m,"png",f);}
 static BufferedImage blank(){return new BufferedImage(W,H,2);}
 static int blend(int a,int b,double t){
 int z=0;for(int k=0;k<=24;k+=8)z|=(int)round((a>>>k&255)*(1-t)+(b>>>k&255)*t)<<k;return z;}
 static BufferedImage old(int i,String p)throws Exception{return ImageIO.read(new File("../../hair-8views-v4/"+p+"/"+dirs[i]+".png"));}
 static boolean opaque(int c){return (c>>>24)>180;}
 static boolean covered(BufferedImage[] p,int x,int y){return (p[2].getRGB(x,y)>>>24)>=100||(p[4].getRGB(x,y)>>>24)>=100;}
 static boolean seam(BufferedImage ref,int x,int y,int dx){
 for(int k=1;k<=6;k++)if(!dark(ref.getRGB(x+dx*k,y)))return false;
 return true;}
 static BufferedImage tile(BufferedImage src,int i){
 var o=new BufferedImage(320,360,2);var g=o.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 g.drawImage(src,0,0,320,360,(int)round(542.75*i),57,(int)round(542.75*(i+1)),668,null);g.dispose();return o;}
 static double radial(int x,int y,int cx,int cy,int rx,int ry){
 return min(1,max(0,(1-hypot((x-cx)/(double)rx,(y-cy)/(double)ry))*5));}
 static double mae(BufferedImage a,BufferedImage b,int[] box){
 long v=0;for(int y=box[1];y<box[3];y++)for(int x=box[0];x<box[2];x++){
 int c=a.getRGB(x,y),d=b.getRGB(x,y);
 for(int k=0;k<24;k+=8)v+=abs((255-(c>>k&255))*(c>>>24)-(255-(d>>k&255))*(d>>>24));}
 return v/(765.*(box[2]-box[0])*(box[3]-box[1]));}
 public static void main(String[] args)throws Exception{
 marks();var fine=new PrintWriter(new File(root,"fine.csv"));fine.println("view,dx,bracketV4,bracketV5,clearAlphaV4,clearAlphaV5");var rois=new PrintWriter(new File(root,"regions.csv"));rois.println("view,region,x0,y0,x1,y1,maeV4,maeV5");var tests=new PrintWriter(new File(root,"motion.csv"));tests.println("view,dx,totalV4,seamV4,skinV4,otherV4,clearV4,totalV5,seamV5,skinV5,otherV5,clearV5,addedUnderlap");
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
 if(i==6||i==7){
 var guide=tile(sheet,i-4);
 for(int y=110;y<244;y++)for(int x=235;x<380;x++){
 int b=base.getRGB(x,y),r=ref.getRGB(x,y);
 double eye=i==6?radial(x,y,277,145,20,18):max(radial(x,y,268,149,13,14),radial(x,y,306,143,21,16));
 double ear=i==6?radial(x,y,323,164,18,25):0;
 double collar=i==7?radial(x,y,313,223,40,24):0;
 double w=max(max(eye,ear),collar);if(w==0)continue;
 boolean hair=covered(prev,x,y)||opaque(prev[3].getRGB(x,y));
 if(!hair&&opaque(r)&&opaque(b)){
 if(i==6&&y<139&&x>262&&x<295)w=max(w,radial(x,y,278,131,18,10));
 if(i==7&&y<140)w*=max(0,(y-132)/8.);
 if(i==6&&x>305&&x<319&&y>155&&y<176&&dark(r))continue;
 if((i==7&&x<271||i==6&&x<266)&&dark(r)&&!dark(b))continue;
 base.setRGB(x,y,blend(b,r,w));
 }else if(hair&&opaque(b)){
 int c=guide.getRGB(x-160,y-25);
 if(skin(c)&&skin(b)&&abs((b>>8&255)-(c>>8&255))<24)base.setRGB(x,y,blend(b,c,.42*w));
 if(collar>0&&opaque(c)&&(c>>8&255)>153&&(b>>8&255)>150&&(c&255)<245)base.setRGB(x,y,blend(b,c,.58*collar));
 }
 }}
 if(i==3||i==5){
 var guide=tile(sheet,i==3?0:1);
 for(int y=111;y<349;y++)for(int x=210;x<431;x++){
 int c=prev[3].getRGB(x,y),r=ref.getRGB(x,y),b=base.getRGB(x,y);
 int g=guide.getRGB(x-160,y-25);
 if(i==3?x<346:x>288)continue;
 // Pin ear-side edge ink and keep the strand continuous underneath its attachment.
 if(y<195&&y>134&&opaque(c)&&dark(c)){
 boolean tip=i==3?x<=375:x>=272;
 if(tip&&opaque(prev[4].getRGB(x,y))&&skin(b)&&!dark(prev[3].getRGB(x-1,y))&&!dark(prev[3].getRGB(x+1,y)))pieces[3].setRGB(x,y,0);
 }
 if(opaque(c)&&(r>>>24)>250&&dark(c)&&!covered(prev,x,y)&&y>187){
 // Shoulder-side backing narrows below the collar. Leave a moving edge.
 int dir=i==3?1:-1;
 int in=0,out=0;
 while(in<12&&dark(prev[3].getRGB(x-dir*(in+1),y)))in++;
 while(out<12&&dark(prev[3].getRGB(x+dir*(out+1),y)))out++;
 double t=min(1,max(0,(y-156)/79.));
 double free=.1+.3*t+max(0,(y-282)/95.);
 double fade=min(1,min((y-187)/20.,(i==3?356-y:326-y)/65.));
 if(in+out>4&&fade>0){
 double a=.9*fade*min(1,max(0,(out-free)*.84))*max(0,1.-max(0,in-4)*.12);
 if(dark(g))a=min(.91,a*1.07);
 if(i==3&&y>=229&&y<269)a*=max(.14,min(1,(y-241)/19.));
 if(a>.05){pieces[4].setRGB(x,y,(c&0xffffff)|((int)(a*255)<<24));overlap++;}
 }
 if(y>=210&&y<242&&opaque(b)&&skin(g)&&skin(b))base.setRGB(x,y,blend(b,g,.26));
 }
 }}
 // Taper the abrupt ends of narrow underlaps by sampling the neighbouring rows.
 if(i==3||i==5){
 var p=pieces[4];var snapshot=p.getRGB(0,0,W,H,null,0,W);
 for(int y=197;y<341;y++)for(int x=219;x<432;x++){
 int c=prev[3].getRGB(x,y);
 if(!dark(c)||covered(prev,x,y)||(ref.getRGB(x,y)>>>24)<247)continue;
 int sum=0;
 for(int h=-4;h<=4;h++)sum+= (5-abs(h))*(snapshot[(y+h)*W+x]>>>24);
 int a=sum/25; if(a>0)p.setRGB(x,y,(c&0xffffff)|max(0,min(250,3*(a-71)))<<24);
 }
 }
 // Release the outer edge over a short span below the ear, without a fixed tip.
 if(i==5)for(int y=186;y<238;y++)for(int x=255;x<=278;x++){
 int c=pieces[4].getRGB(x,y);
 if(!dark(pieces[3].getRGB(x,y))||!dark(c))continue;
 int n=0;while(n<6&&dark(prev[3].getRGB(x-n-1,y)))n++;
 double edge=min(1,max(0,(y-186)/27.))*4.3;
 double a=min(1,max(0,n+1-edge));
 if(a<1)pieces[4].setRGB(x,y,(c&0xffffff)|((int)(a*(c>>>24))<<24));
 }
 // Follow the right shoulder diagonal with the backing instead of ending on a horizontal row.
 if(i==3)for(int y=223;y<=260;y++)for(int x=372;x<402;x++){
 int c=prev[3].getRGB(x,y);
 if(!dark(c)||!dark(ref.getRGB(x,y)))continue;
 int edge=x;
 while(edge<410&&dark(prev[3].getRGB(edge+1,y)))edge++;
 double w=min(1,max(0,(edge-x+.65)/3.7));
 double blendWeight=min(1,min(y-223,260-y)/10.);
 int a=pieces[4].getRGB(x,y)>>>24;
 int target=(int)round(w*249);
 int alpha=(int)round(a*(1-blendWeight)+target*blendWeight);
 pieces[4].setRGB(x,y,(c&0xffffff)|(alpha<<24));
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
 if(bracket)F[idx]++;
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
 fine.close();tests.close();rois.close();save(grid,"heads");save(full,"bodies");
 }
}
