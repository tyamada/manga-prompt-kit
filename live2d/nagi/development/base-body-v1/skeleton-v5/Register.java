import javax.imageio.*;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
class Register{
 public static void main(String[] args)throws Exception{
 var hand=new BufferedImage(192,288,2);var a=hand.createGraphics();
 a.drawImage(ImageIO.read(new File("rear-hand.png")).getScaledInstance(192,288,Image.SCALE_AREA_AVERAGING),0,0,null);a.dispose();
 for(String n:new String[]{"right135","left135"}){
 boolean left=n.startsWith("left");
 var src=ImageIO.read(new File("../skeleton-v4/art/"+n+".png"));
 var im=new BufferedImage(992,1586,2);var g=im.createGraphics();
 g.setComposite(AlphaComposite.Src);g.drawImage(src,0,0,null);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 // Match the original wrist and preserve the thigh in front of the far hand.
 for(int y=806;y<=946;y++){
 double t=Math.min(1,(y-806)/49.),u=Math.max(0,Math.min(1,(y-855)/80.));
 for(int side:new int[]{-1,1}){
 boolean near=left==(side==-1);
 double pos=near?(left?366:626):(left?625:367);
 double palm=near?(left?355:637):(left?624:368);
 double tip=near?(left?355:637):(left?631:361);
 double x=pos+(palm-pos)*t+(tip-palm)*u;
 double w=(near?.182:.12)*(1-t)+(near?.133:.126)*t;
 int edge;
 if(near){
 // Follow the long outline of the trouser leg where the old hand overlaps it.
 double s=Math.max(0,(y-855)/85.);
 edge=(int)Math.round((left?385:606)+side*(t*4-(left?14:10)*s));
 if(y<855)edge=(int)Math.round((left?385:606)+side*t*5);
 int ref=left?393:601;
 for(int d=0;d<22;d++){
 int col=d<4?src.getRGB(ref-side*d,940):src.getRGB(edge-side*22,y);
 im.setRGB(edge-side*d,y,col);
 }
 }else{
 edge=left?600:395;
 for(;edge>320&&edge<670;edge+=side){
 int p=src.getRGB(edge,y);
 if(p>=0||((p>>16)&255)>(p&255)+15)break;
 }
 if(y>=905)edge=left?606-(y-905)/5:388+(y-905)/5;
 }
 int lo=side<0?300:edge,hi=side<0?edge+1:700;
 g.setClip(lo,y,hi-lo,1);g.setComposite(near?AlphaComposite.SrcOver:AlphaComposite.Src);
 if(near){g.setComposite(AlphaComposite.Clear);g.fillRect(lo,y,hi-lo,1);g.setClip(lo-20,y,hi-lo+40,1);g.setComposite(AlphaComposite.SrcOver);}
 g.drawImage(hand,new java.awt.geom.AffineTransform(-side*w*1024/192,0,0,.124*1536/288,x+side*w*490,806-422*.124),null);
 }}
 g.dispose();ImageIO.write(im,"png",new File("art/"+n+".png"));
 }}}
