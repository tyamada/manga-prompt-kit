import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;

// Run from hair-8views-v1/audit with Audit on the classpath
public class Rebuild extends Audit {
 static File root=new File("../../hair-8views-v2");
 static void save(BufferedImage m,String name)throws Exception{
 File f=new File(root,name+".png");f.getParentFile().mkdirs();ImageIO.write(m,"png",f);}
 static Polygon poly(int... a){Polygon p=new Polygon();for(int i=0;i<a.length;i+=2)p.addPoint(a[i],a[i+1]);return p;}
 // coordinates on a 320 x 455 crop, origin (160,25)
 static Polygon[] fringe={
 poly(108,41,140,16,188,16,207,44,211,77,202,108,160,133,144,134,149,106,125,115,114,102,110,75),
 poly(151,10,180,13,233,46,240,110,222,147,211,148,211,114,188,131,153,114,134,95,132,57),
 poly(186,13,247,56,226,134,184,115,166,92,168,53),
 poly(201,25,272,64,253,141,224,134,215,86),
 new Polygon(),poly(100,26,71,82,90,150,116,112,123,80),
 poly(87,12,112,20,141,49,151,81,136,102,99,135,69,131),
 poly(79,16,134,17,153,40,166,75,164,110,115,128,98,122,94,157,62,143,53,74)};
 static Polygon[] near={
 poly(112,99,145,135,128,164,127,209,140,330,132,332,106,313,97,260,115,207),
 poly(130,93,160,111,151,168,166,228,192,337,152,344,136,231),
 poly(159,86,201,110,177,170,189,202,224,279,216,339,186,339,160,234,160,149),
 poly(214,79,236,105,245,190,268,251,263,355,230,349,209,225,203,180),
 new Polygon(),poly(79,115,110,78,119,133,121,203,82,344,53,341,81,230),
 poly(150,78,161,125,155,149,172,151,162,211,153,222,120,341,101,341,104,259,132,193,133,155,121,153),
 poly(165,86,190,115,205,144,192,207,181,248,178,348,145,344,144,251,171,181,150,158)};
 static Polygon[] far={
 poly(211,100,208,158,210,205,224,285,218,311,194,332,184,326,197,204,195,163,180,147,182,120),
 poly(212,144,212,164,216,218,253,307,220,351,193,274,190,203,196,159,209,119),
 new Polygon(),new Polygon(),new Polygon(),new Polygon(),
 poly(126,167,140,174,132,211,124,210),
 poly(90,144,105,151,104,178,103,210,94,351,65,339,77,218,91,180)};

 // protect eyes, brows, jaw lines and ribbon
 static Polygon[] face={
 poly(125,119,142,117,151,133,175,115,199,119,192,154,163,180,129,160),
 poly(153,116,177,115,186,134,202,116,215,117,211,151,191,181,155,162),
 poly(183,118,209,115,217,129,243,146,214,183,177,171),
 poly(215,168,222,176,212,179,195,171),
 new Polygon(),poly(119,149,130,172,139,172,129,186,116,165),
 poly(104,117,132,116,129,153,139,156,107,182,83,173,81,132),
 poly(101,119,113,119,116,127,139,114,165,117,152,159,127,181,103,162)};
 static boolean trueIfDark(int c){return dark(c);}
 static boolean hair(int i,int x,int y,int c){
 int r=c>>16&255,g=c>>8&255,b=c&255;
 if((c>>>24)==0||y<15||face[i].contains(x,y)&&!(i==7&&x<118&&y>150))return false;
 if(y>305&&y<360&&i==0&&x>135&&x<185)return false;
 if(y>335&&y<432&&i==1&&x<75)return trueIfDark(c); if(y>335&&i!=0&&!lower(i,0,x+160,y+25))return false;
 if(i==0&&y>=357&&x>=112&&x<215)return false;
 if(i==0&&y>=415&&x>=83&&x<240)return false;


 if(y>180&&i==1&&g>r+5)return false; if(y>180&&b-g<6&&g>r+5)return false;
 return r<150&&g<148&&b>=r-1&&b>=g-1&&g<=r+16;
 }
 static BufferedImage blank(){return new BufferedImage(W,H,2);}

 public static void main(String[] args)throws Exception{
 marks();
 var sheet=ImageIO.read(new File(root,"under.png"));
 var grid=new BufferedImage(6*260,8*345,1);var gg=page(grid);
 var full=new BufferedImage(6*180,8*512,1);var gf=page(full);
 try(var log=new PrintWriter(new File(root,"verify.csv"))){
 log.println("view,visiblePixelDiff,alphaDiff,headIoU,chestIoU,bangs,side,back,headWhiteMAE,headOver20");
 for(int i=0;i<8;i++){
 var ref=read(i,0);var old=read(i,1);var side=read(i,3);
 var base=blank();var pieces=new BufferedImage[]{null,base,blank(),blank(),blank()};
 int[] adjust={0,9,5,1,0,-4,-15,-13};
 int[] count=new int[5];
 boolean[] raw=new boolean[W*H],keep=raw.clone();int[] q=new int[W*H];
 for(int y=0;y<455;y++)for(int x=0;x<320;x++){
 int z=(y+25)*W+x+160;
 raw[z]=hair(i,x,y,ref.getRGB(x+160,y+25));}
 for(int z=0;z<raw.length;z++)if(raw[z]){
 int n=1;q[0]=z;raw[z]=false;int t=999;
 for(int k=0;k<n;k++){int w=q[k];t=min(t,w/W);
 for(int d:new int[]{-1,1,-W,W,W-1,W+1,-W-1,-W+1})if(raw[w+d]){q[n++]=w+d;raw[w+d]=false;}}
 if(n>95&&t<390)for(int k=0;k<n;k++){
 int a=q[k],x=a%W-160,y=a/W-25;
 int rad=1;
 for(int l=-rad;l<=rad;l++)for(int h=-rad;h<=rad;h++)if(l*l+h*h<=rad*rad+1)keep[a+l*W+h]=true;}}

 for(int Y=0;Y<H;Y++)for(int X=0;X<W;X++){
 int x=X-160,y=Y-25,c=ref.getRGB(X,Y);
 if(x<0||x>=320||y<0||y>=455){base.setRGB(X,Y,c);continue;}
 boolean cut=keep[Y*W+X]&&(c>>>24)!=0;
 if(!cut&&y>184&&!(i==3&&y<217&&x>=120&&x<208)){base.setRGB(X,Y,c);continue;}
 int part=fringe[i].contains(x,y)?2:near[i].contains(x,y)||far[i].contains(x,y)?3:4;
 if(y<174&&i==7&&x<106&&y>=133)part=3;
 if(i==0&&y>144&&y<210&&x>128&&x<195)part=4;
 if(i==1&&y>133&&y<199&&x>151&&x<202)part=4;
 if(i==7&&y>140&&y<214&&x>108&&x<183)part=4;
 if(cut){pieces[part].setRGB(X,Y,c);count[part]++;}
 if(y>184&&(c>>>24)<180&&!(i==3&&y<217&&x>=120&&x<208))continue;
 int under=old.getRGB(X-adjust[i],Y+new int[]{5,2,7,-1,0,-3,-4,1}[i]);
 if(y<(i==3||i==5?218:205)&&y>4&&x>=12&&x<=305){
 int u=(int)((i%4*300+x-10-new int[]{3,2,0,0,0,0,4,3}[i]+.5)*sheet.getWidth()/1200.);
 int v=(int)((i/4*300+y-new int[]{0,1,0,-2,0,0,-1,0}[i]+.5-(y<135?0:min(1.,(y-135)/35.)*new int[]{-2,-1,-1,0,0,0,-1,-2}[i]))*sheet.getHeight()/600.);
 under=sheet.getRGB(u,v);
 if((under>>8&255)>246&&(under&255)>246&&(under>>16&255)>246)under=0;
 }
 if((i==3||i==5)&&y>=201&&y<218){
 int d=old.getRGB(X-adjust[i],Y+(i==3?-1:-3));
 double w=(y-201)/17.;
 if((under>>>24)>190&&(d>>>24)>195){
 int col=0xff000000;
 for(int k=0;k<24;k+=8)col|=(int)round(w*(d>>k&255)+(1-w)*(under>>k&255))<<k;
 under=col;
 }else if((d>>>24)<100&&y>=211)under=d;}
 if(y>=185&&y<300&&i==1&&x>=158&&x<=213&&(c>>8&255)>(c>>16&255)+9&&cut){pieces[part].setRGB(X,Y,0);under=c;}

 if(y<185){
 if(x<14||x>301||y<12)under=0;
 if(!cut&&face[i].contains(x,y)&&i!=3&&i!=5&&i!=4){
 double w=0;
 for(int k:new int[]{0,2,6,8}){
 int[] p=pt[i][0]; if(p[k]==0)continue;
 double d=hypot((X-p[k])/(k<4?16.:11.),(Y-p[k+1])/(k<4?9.:7.));
 w=max(w,min(1,(1.12-d)*4));}
 if(w>0&&((c>>>24)>200)&&(under>>>24)>0){
 int blend=0xff000000;
 for(int k=0;k<24;k+=8)blend|=(int)round(w*(c>>k&255)+(1-w)*(under>>k&255))<<k;
 under=blend;}}
 if(!cut&&(i==0||i==1||i==7||i==2||i==6)&&y>=135&&y<185){
 if(skin(c)&&y>=162&&(under>>>24)>100)under=c;
 if(i==2&&y>168&&x>=147&&x<160&&skin(c))under=c;
 if(y>=159&&face[i].contains(x,y)&&!dark(c))under=c;}
 }
 if(!cut&&y>=139&&y<185&&(under>>>24)<128&&(c>>>24)>230&&i!=4){
 if(skin(c))under=c;
 else if((c>>16&255)<140&&x>76&&x<231)pieces[4].setRGB(X,Y,c);
 }
 base.setRGB(X,Y,under);
 if(i==4&&y<91&&(c>>>24)>245&&abs(x-160)<60&&y<112-sqrt(max(0,68*68-(x-160)*(x-160)))&&part==4)pieces[2].setRGB(X,Y,c);
 if(i==4&&y>104&&y<335&&part==4){
 int d=side.getRGB(X,Y);if(dark(d)&&abs(x-160)>24)pieces[3].setRGB(X,Y,d);}
 }
 var out=blank();save(base,"bare/"+dirs[i]);
 int[] order=i>=3&&i<=5?new int[]{1,2,3,4}:new int[]{1,4,3,2};
 for(int k:order){
 var p=pieces[k];if(k>1)save(p,"layers/"+layers[k]+"/"+dirs[i]);
 p=ImageIO.read(new File(root,(k==1?"":"layers/")+layers[k]+"/"+dirs[i]+".png"));var painter=out.createGraphics();if(k==1)painter.setComposite(AlphaComposite.Src);painter.drawImage(p,0,0,null);painter.dispose();}
 for(int k=2;k<=4;k++){count[k]=0;for(int y=0;y<H;y++)for(int x=0;x<W;x++)if((pieces[k].getRGB(x,y)>>>24)>0)count[k]++;}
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
 save(grid,"heads");save(full,"bodies");
 }
}
