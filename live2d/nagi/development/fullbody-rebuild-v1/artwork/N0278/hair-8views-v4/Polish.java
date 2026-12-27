import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

// Run from hair-8views-v1/audit with Audit on the classpath
public class Polish extends Audit {
 static File root=new File("../../hair-8views-v4");
 static void save(BufferedImage m,String name)throws Exception{
 File f=new File(root,name+".png");f.getParentFile().mkdirs();ImageIO.write(m,"png",f);}
 static BufferedImage blank(){return new BufferedImage(W,H,2);}
 static int blend(int a,int b,double t){
 int z=0;for(int k=0;k<=24;k+=8)z|=(int)round((a>>>k&255)*(1-t)+(b>>>k&255)*t)<<k;return z;}
 static BufferedImage old(int i,String p)throws Exception{return ImageIO.read(new File("../../hair-8views-v3/"+p+"/"+dirs[i]+".png"));}
 static boolean opaque(int c){return (c>>>24)>180;}
 static boolean covered(BufferedImage[] p,int x,int y){return (p[2].getRGB(x,y)>>>24)>=100||(p[4].getRGB(x,y)>>>24)>=100;}
 static boolean seam(BufferedImage ref,int x,int y,int dx){
 for(int k=1;k<=6;k++)if(!dark(ref.getRGB(x+dx*k,y)))return false;
 return true;}
 static BufferedImage tile(BufferedImage src,int i){
 var o=new BufferedImage(320,360,2);var g=o.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 g.drawImage(src,0,0,320,360,418*(i%4),i/4*471,418*(i%4+1),i/4*471+470,null);g.dispose();return o;}
 public static void main(String[] args)throws Exception{
 marks();var tests=new PrintWriter(new File(root,"motion.csv"));tests.println("view,dx,totalV3,seamV3,skinV3,otherV3,clearV3,totalV4,seamV4,skinV4,otherV4,clearV4,addedUnderlap");
 var sheet=ImageIO.read(new File(root,"roots.png"));
 var grid=new BufferedImage(6*260,8*345,1);var gg=page(grid);
 var full=new BufferedImage(6*180,8*512,1);var gf=page(full);
 try(var log=new PrintWriter(new File(root,"verify.csv"))){
 log.println("view,visiblePixelDiff,alphaDiff,headIoU,chestIoU,bangs,side,back,headWhiteMAE,headOver20");
 for(int i=0;i<8;i++){
 var ref=read(i,0);var base=old(i,"bare");var pieces=new BufferedImage[]{null,base,blank(),blank(),blank()};
 int[] count=new int[5];
 var prev=new BufferedImage[]{null,old(i,"bare"),old(i,"layers/bangs"),old(i,"layers/side"),old(i,"layers/back")};
 var clean=tile(sheet,i);var shirt=tile(ImageIO.read(new File("../../hair-8views-v3/repair.png")),i);
 for(int k=2;k<=4;k++)pieces[k]=old(i,"layers/"+layers[k]);
 int overlap=0;
 for(int y=35;y<350;y++)for(int x=34;x<285;x++){
 int X=x+160,Y=y+25,r=ref.getRGB(X,Y),b=base.getRGB(X,Y);
 boolean hair=covered(prev,X,Y)||opaque(prev[3].getRGB(X,Y));
 if(y>=101&&y<=190&&!hair&&opaque(r)&&opaque(b)){
 if(skin(r)&&skin(b)){
 double w=1;
 for(int j=-4;j<=4;j++)for(int l=-4;l<=4;l++)if(dark(ref.getRGB(X+j,Y+l)))w=min(w,hypot(j,l)/4.);
 if(y>132&&x>104&&x<203)w=max(w,.55);
 if(y<120)w*=.32;
 if(i==5&&y>136)w=1;
 for(int a=-4;a<=4;a++)for(int f=-4;f<=4;f++)if(covered(prev,X+a,Y+f)||opaque(prev[3].getRGB(X+a,Y+f)))w=min(w,max(0,(hypot(a,f)-1.5)/3.));
 base.setRGB(X,Y,blend(b,r,w));
 }else if(!dark(r)&&!skin(r)&&!skin(b)&&y<135)base.setRGB(X,Y,blend(b,r,.42));
 }
 if(i==7&&x>=125&&x<=166&&y>96&&y<117&&!hair&&opaque(r)&&opaque(b)){
 double d=hypot((x-145)/22.,(y-106)/10.);
 if(d<1.1)base.setRGB(X,Y,blend(b,r,min(1,(1.1-d)*4)));
 }
 if(i==5&&y>117&&y<183&&!hair&&skin(r)&&skin(b))base.setRGB(X,Y,blend(b,r,.85));
 if(y>=180&&y<345&&i!=4){
 int c=shirt.getRGB(x,y);
 if(opaque(b)&&opaque(c)&&(c>>8&255)<241){
 int dist=15;
 for(int j=-9;j<=9;j++)if((prev[3].getRGB(X+j,Y)>>>24)>90)dist=min(dist,abs(j));
 double w=max(0,1-dist/10.)*min(1,(345-y)/35.);
 if(i==3||i==5)w=max(w,min(1,(345-y)/55.)*.55);
 if(y>207&&y<269&&((r>>8&255)>(r>>16&255)+16)&&!hair)w=0;
 if(!hair)w*=.24;
 if(w>0)base.setRGB(X,Y,blend(b,c,w*(y>212?.16:.6)));
 }}
 // Keep the outside silhouette and redistribute the root between the three layers.
 double cx=switch(i){case 0->x<160?117:205;case 1->140;case 2->164;case 3->214;case 4->x<160?116:204;case 5->112;case 6->152;default->181;};
 if(y>=75&&y<123&&abs(x-cx)<24&&dark(r)&&i!=4){
 int q=clean.getRGB(x,y);
 double step=abs(x-cx);
 double f=max(0,min(1,(y-90)/32.));
 double sign=i==0?(x<160?1:-1):i<=3?1:-1;
 double offset=sign*(10*(1-f)*(1-f));
 double span=.4+f*f*(i==3||i==5?7:12);
 if(y>99&&y<115&&abs(x-cx-offset+sign*(115-y)*.45)<1.1)span+=abs(x-cx-offset);
 boolean lock=y>92&&abs(x-cx-offset)<span;
 if(y>97&&dark(q)&&step<10)lock=true;
 if(y>115&&opaque(prev[3].getRGB(X,Y))&&step<14)lock=true;
 if(y>=105&&i==4)lock=false;
  if(lock){
 pieces[3].setRGB(X,Y,r);
 if(i!=3&&i!=5&&opaque(pieces[2].getRGB(X,Y))){
 pieces[2].setRGB(X,Y,0);pieces[4].setRGB(X,Y,r);}
 }else if(opaque(prev[3].getRGB(X,Y))){
 int p=4;
 if(opaque(prev[2].getRGB(X,Y)))p=2;
 pieces[p].setRGB(X,Y,r);pieces[3].setRGB(X,Y,0);}
 }
 }
 if(i==4)for(int y=99;y<280;y++)for(int x=70;x<=250;x++){
 int X=x+160,Y=y+25;
 if(y<147&&abs(abs(x-160)-45)<13){
 int c=clean.getRGB(x,y);double f=min(1,max(0,(y-114)/32.));
 if(y<145&&opaque(pieces[4].getRGB(X,Y))){
 int a=pieces[3].getRGB(X,Y);
 if(dark(c))pieces[3].setRGB(X,Y,opaque(a)?blend(c,a,f):c);
 else if(y<128)pieces[3].setRGB(X,Y,0);
 }}
 if(y>=179&&y<268&&abs(x-160)<90){
 int b=base.getRGB(X,Y),q=shirt.getRGB(x,y);
 if(opaque(b)&&opaque(q)&&(q>>8&255)<241)base.setRGB(X,Y,blend(b,q,.76*sin(PI*(y-179)/89.)));
 }}
 // Repair cloth luminance under each front lock from the two sides of the seam.
 for(int Y=230;Y<359;Y++)for(int X=210;X<430;X++){
 if(i!=1&&i!=7&&i!=2&&i!=6)continue;
 if(!opaque(prev[3].getRGB(X,Y)))continue;
 int b=base.getRGB(X,Y);
 if(!opaque(b)||(b>>8&255)<137)continue;
 int l=X,h=X;
 while(l>X-32&&opaque(prev[3].getRGB(l,Y)))l--;
 while(h<X+32&&opaque(prev[3].getRGB(h,Y)))h++;
 int a=prev[1].getRGB(l,Y),c=prev[1].getRGB(h,Y);
 boolean left=opaque(a)&&(a>>8&255)>140,right=opaque(c)&&(c>>8&255)>140;
 if(!left&&!right)continue;
 int ink=left&&right?blend(a,c,(X-l)/(double)(h-l)):left?a:c;
 int av=0;
 for(int d=1;d<=3;d++){
 for(int yy:new int[]{Y-d,Y+d}){
 int nc=prev[1].getRGB(left?l:h,yy);
 if(opaque(nc)&&(nc>>8&255)>149){av++;ink=blend(ink,nc,1./(av+1));}
 }}

 base.setRGB(X,Y,blend(b,ink,.38*min(1,min(h-X,X-l)/2.)));
 }
 // Keep the fringe behind the temple free of isolated strips in rear views.
 if(i==3||i==5)for(int Y=135;Y<320;Y++)for(int X=220;X<419;X++){
 int c=pieces[2].getRGB(X,Y);if((c>>>24)==0)continue;
 double u=(Y-135)/40.;
 double border=i==5?276-24*u*u:366+23*u*u;
 if(Y<165&&(i==5?X<border:X>border))continue;
 if(dark(c)&&!opaque(pieces[3].getRGB(X,Y)))pieces[3].setRGB(X,Y,c);
 if(!opaque(pieces[4].getRGB(X,Y))&&!(opaque(pieces[3].getRGB(X,Y))&&dark(c)))pieces[4].setRGB(X,Y,c);
 pieces[2].setRGB(X,Y,0);}
 if(i==5||i==3)for(int y=112;y<218;y++)for(int x=230;x<410;x++){
 int c=pieces[4].getRGB(x,y);
 if(!opaque(c)||!opaque(pieces[3].getRGB(x,y)))continue;
 double edge=i==5?273+2.2*sin((y-133)/18.):364-1.8*sin((y-133)/18.);
 if((i==5?x<edge:x>edge)&&y>146&&dark(c)&&!opaque(pieces[2].getRGB(x,y)))pieces[4].setRGB(x,y,0);
 }
 // Only extend toward neighbouring hair, leave the free silhouette and skin-facing edges open.
 for(int y=65;y<366;y++)for(int x=200;x<440;x++){
 int c=pieces[3].getRGB(x,y);
 if(!opaque(c)||!dark(ref.getRGB(x,y))||covered(pieces,x,y))continue;
 boolean join=false;
 for(int d:new int[]{-1,1}){
 boolean solid=true;
 for(int n=1;n<=9;n++){
 if(!dark(ref.getRGB(x+n*d,y)))solid=false;
 if(solid&&covered(prev,x+n*d,y)&&dark(ref.getRGB(x+n*d,y)))join=true;
 }}
 if(join){int p=4;pieces[p].setRGB(x,y,ref.getRGB(x,y));overlap++;}
 }
 // Round the ear-side boundary, narrowing the hidden lock progressively below the lobe.
 if(i==3||i==5)for(int y=141;y<233;y++)for(int x=226;x<411;x++){
 int c=pieces[3].getRGB(x,y);
 if(!dark(c)||!dark(ref.getRGB(x,y)))continue;
 double t=(y-144)/85.;
 double edge=i==5?258+6*t*t:381-10*t*t;
 if((i==5?x>edge:x<edge)&&(ref.getRGB(x,y)>>>24)>246&&y<223-2*abs(x-edge))pieces[4].setRGB(x,y,ref.getRGB(x,y));
 }
 // Support subpixel outlines of the long lock where a dark hair mass is immediately behind.
 for(int y=120;y<338;y++)for(int x=213;x<425;x++){
 int c=pieces[3].getRGB(x,y); if(!opaque(c)||covered(pieces,x,y)||!dark(c))continue;
 if((base.getRGB(x,y)>>>24)>100)continue;
 if((i==1||i==7||i==2||i==6)&&y<245){
 if(dark(ref.getRGB(x-2,y))&&dark(ref.getRGB(x+2,y))){
 pieces[4].setRGB(x,y,c);overlap++;}}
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
 int missing=0,gaps=0,skinN=0,cloth=0,clear=0;
 for(int y=65;y<340;y++)for(int x=200;x<440;x++){
 if((pp[3].getRGB(x,y)>>>24)<190||(pp[3].getRGB(x-dx,y)>>>24)>100)continue;
 if((pp[4].getRGB(x,y)>>>24)<100&&(pp[2].getRGB(x,y)>>>24)<100&&dark(ref.getRGB(x,y))){missing++;if(seam(ref,x,y,dx<0?1:-1))gaps++;else if(skin(pp[1].getRGB(x,y)))skinN++;else if(opaque(pp[1].getRGB(x,y)))cloth++;else clear++;}
 }tests.print(","+missing+","+gaps+","+skinN+","+cloth+","+clear);}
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
