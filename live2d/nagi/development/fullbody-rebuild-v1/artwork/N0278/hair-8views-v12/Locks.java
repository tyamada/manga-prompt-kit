import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

// Run from hair-8views-v1/audit with Audit on the classpath
public class Locks extends Audit {
 static File root=new File("../../hair-8views-v12");
 static void save(BufferedImage m,String name)throws Exception{
 File f=new File(root,name+".png");f.getParentFile().mkdirs();ImageIO.write(m,"png",f);}
 static BufferedImage blank(){return new BufferedImage(W,H,2);}
 static int blend(int a,int b,double t){
 int z=0;for(int k=0;k<=24;k+=8)z|=(int)round((a>>>k&255)*(1-t)+(b>>>k&255)*t)<<k;return z;}
 static BufferedImage old(int i,String p)throws Exception{return ImageIO.read(new File("../../hair-8views-v11/"+p+"/"+dirs[i]+".png"));}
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
 marks();var positions=new PrintWriter(new File(root,"points.csv"));positions.println("angle,version,dx,x,y");var fine=new PrintWriter(new File(root,"fine.csv"));fine.println("view,dx,bracketV11,bracketV12,clearAlphaV11,clearAlphaV12");var rois=new PrintWriter(new File(root,"regions.csv"));rois.println("view,region,x0,y0,x1,y1,maeV11,maeV12");var tests=new PrintWriter(new File(root,"motion.csv"));tests.println("view,dx,totalV11,seamV11,skinV11,otherV11,clearV11,totalV12,seamV12,skinV12,otherV12,clearV12,addedUnderlap");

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

 // Keep the solid portions of both short locks; move the shaded cheek edge with the ink.
 var target=old(i,"stack");var flags=new int[640*1024];
 for(int y=130;y<370;y++)for(int x=260;x<420;x++){
 int s=prev[3].getRGB(x,y),r=target.getRGB(x,y),b=base.getRGB(x,y);
 int k=i==3?2:4;
 if(i==3&&y==353&&(x==391||x==392)){pieces[2].setRGB(x,y,s);pieces[3].setRGB(x,y,0);overlap++;continue;}
 if(i==3&&y>=332&&y<=364&&x>=390&&x<=398&&(b>>>24)==0&&(r>>>24)>0&&x<399-.26*(y-344)){ if((s>>>24)>0){pieces[4].setRGB(x,y,0);pieces[2].setRGB(x,y,r);pieces[3].setRGB(x,y,0);flags[y*640+x]=1;overlap++;}continue;} if(i==6&&((y>=177&&y<=178&&x>=288&&x<=291)||(y>=186&&y<=187&&x==300))&&(prev[4].getRGB(x,y)>>>24)>0){
 pieces[3].setRGB(x,y,prev[4].getRGB(x,y));pieces[4].setRGB(x,y,0);overlap++;continue;}
 boolean left=i==6&&y>=146&&y<=186&&x>=288&&x<=(y<=172?316:310);
 boolean front=i==0&&y>=149&&y<=175&&((x>=280&&x<=290)||(x>=354&&x<=361));
 if(!left&&!front||!skin(b)||(prev[2].getRGB(x,y)>>>24)>0)continue;
 if((s>>>24)>=180&&(r>>>24)==255&&(r>>8&255)<105){
 double t=left?min(1,max(0,(174.-y)/17.)):min(1,max(0,(169.-y)/9.));
 int a=(int)(215*t);
 if(a>(prev[k].getRGB(x,y)>>>24)){
 pieces[k].setRGB(x,y,(a<<24)|0x413d54);pieces[3].setRGB(x,y,r);flags[y*640+x]=1;overlap++;}
 continue;}
 if((r>>>24)<250||(r>>8&255)<85)continue;
 boolean near=false;
 for(int u=-2;u<=2;u++)for(int z=-2;z<=2;z++)if(dark(prev[3].getRGB(x+u,y+z)))near=true;
 if(!near)continue;
 int tone=left?0xfad2c3:0xf7cebd;
 int alpha=r>>>24;
 if((s>>>24)==0&&((r>>8&255)>203||!left))continue;
 // Solve source-over for a translucent contour instead of carrying opaque flesh-coloured pixels.
 int a=max(24,min(250,(int)round(((tone>>8&255)-(r>>8&255))*1.42)));
 for(int q=0;q<24;q+=8){
 int bg=tone>>q&255,goal=r>>q&255;
 if(goal<bg)a=max(a,255-255*goal/bg);
 if(goal>bg)a=max(a,255*(goal-bg)/(255-bg));}
 if(a>=254)continue;
 int ba=255-(int)round((255-alpha)*255./(255-a));
 if(ba<225)continue;
 int col=a<<24;
 for(int q=0;q<24;q+=8){int bg=tone>>q&255;int goal=r>>q&255;
 col|=min(255,max(0,bg+(int)round((goal-bg)*alpha/(double)a)))<<q;}
 base.setRGB(x,y,(ba<<24)|tone);pieces[3].setRGB(x,y,col);pieces[k].setRGB(x,y,0);flags[y*640+x]=1;overlap++;
 }
 // Match the actual 8-bit compositor, including rounding on translucent edges.
 if(overlap>0){
 for(int step=0;step<12;step++){
 var trial=blank();var pen=trial.createGraphics();
 for(int layer:(i==3||i==5)?new int[]{1,2,3,4}:new int[]{1,4,3,2}){pen.setComposite(layer==1?AlphaComposite.Src:AlphaComposite.SrcOver);pen.drawImage(pieces[layer],0,0,null);}
 pen.dispose();
 for(int y=120;y<400;y++)for(int x=200;x<440;x++){
 int k=(i==3||i==5)?2:4;
 if(flags[y*640+x]==0)continue;
 int a=target.getRGB(x,y),b=trial.getRGB(x,y);
 if(a==b)continue;
 int s=pieces[3].getRGB(x,y);
 if(step==11||(a>>>24)!=(b>>>24)){
 pieces[4].setRGB(x,y,prev[4].getRGB(x,y));base.setRGB(x,y,prev[1].getRGB(x,y));pieces[k].setRGB(x,y,prev[k].getRGB(x,y));pieces[3].setRGB(x,y,prev[3].getRGB(x,y));overlap--;continue;}
 int z=s&0xff000000;
 for(int q=0;q<24;q+=8){
 int delta=(int)round(((a>>q&255)-(b>>q&255))*255./max(1,s>>>24));
 z|=min(255,max(0,(s>>q&255)+delta))<<q;}
 pieces[3].setRGB(x,y,z);
 }}}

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
 if(bracket){F[idx]++;positions.println(dirs[i]+","+(11+idx)+","+dx+","+x+","+y); }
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
