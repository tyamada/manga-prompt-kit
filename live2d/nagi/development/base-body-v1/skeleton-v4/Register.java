import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
class Register{
 static BufferedImage load(String file,int w,int h)throws Exception{
 var b=new BufferedImage(w,h,2);var g=b.createGraphics();
 g.drawImage(ImageIO.read(new File(file+".png")).getScaledInstance(w,h,Image.SCALE_AREA_AVERAGING),0,0,null);g.dispose();return b;
 }
 public static void main(String[] args)throws Exception{
 var hands=load("hands",204,306);var head=load("head",324,324);
 for(String n:"right45 right90 right135 back left135 left90 left45".split(" ")){
 var im=ImageIO.read(new File("../skeleton-v3/art/"+n+".png"));var g=im.createGraphics();
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 int sign=n.startsWith("right")?1:-1;
 if(n.endsWith("90")){
 g.setComposite(AlphaComposite.Src);
 for(int y=65;y<330;y++){
 double t=Math.min(1,Math.max(0,(y-245)/81.));t=t*t*(3-2*t);
 double scale=.229-.022*t;
 double center=496+(sign==1?-9:9)*t;
 g.setClip(310,y,370,1);
 g.drawImage(head,new java.awt.geom.AffineTransform(sign*scale*1254/324,0,0,.241*1254/324,center-sign*(595-27*t)*scale,87-21*.241),null);
 }}
 if(n.endsWith("45")){
 for(int y=806;y<=942;y++){
 double t=Math.min(1,(y-806)/49.),u=Math.max(0,(y-855)/81.);
 double a=sign==1?363:364,b=sign==1?628:627;
 // Re-register the leg edge behind the new hand using the adjacent thigh texture.
 int edge=(int)Math.round(383-6*t+16*u*u+(sign==-1?1:0));
 if(y>=940)edge=393+(y-940)/3;for(int x=315;x<410;x++){
 int xx=sign==1?x:991-x;
 if(x<edge)im.setRGB(xx,y,0);
 else if(y>=812&&y<=942&&x<405){
 int d=x-edge;
 int sx=(int)Math.round(401+4.*d/(405-edge));
 int col=im.getRGB(sign==1?sx:991-sx,y);
 if(d<4){int ref=im.getRGB(sign==1?396+d:595-d,950);
 col=ref;}
 im.setRGB(xx,y,col);
 }}
 int seam=sign==1?614:616;
 for(int x=595;x<630;x++){
 int col=im.getRGB(sign==1?x:991-x,y);
 if(col<0&&((col>>16)&255)>(col&255)+18){seam=x;break;}
 }
 if(y>886){seam=594;while(seam<620){int c0=im.getRGB(sign==1?seam:991-seam,y);if(c0>=0||((c0>>16)&255)>(c0&255)+12)break;seam++;}} if(y>916)seam=Math.min(seam,608-(y-916)/5);for(int side=0;side<2;side++){
 boolean near=side==0;
 double scale=near?.2-.04*t:.162-.028*t+.025*u;
 double pos=near?a-5*t+u*4:b+10*t-3*u;
 int lo=near?310:seam,hi=near?405:685;
 g.setClip(sign==1?lo:992-hi,y,hi-lo,1);
 g.setComposite(near?AlphaComposite.SrcOver:AlphaComposite.Src);
 g.drawImage(hands,new java.awt.geom.AffineTransform(sign*scale*1024/204,0,0,.133*1536/306,496+sign*(pos-496-scale*(near?240:784)),806-446*.133),null);
 }
 }}
 g.dispose();ImageIO.write(im,"png",new File("art/"+n+".png"));
 }}}
