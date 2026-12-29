import java.io.*;
import javax.imageio.*;
import java.awt.*;
import java.awt.image.*;
class Register{
 public static void main(String[] args)throws Exception{
 var feet=ImageIO.read(new File("feet.png"));var heads=ImageIO.read(new File("heads.png"));
 int i=-1;
 for(String n:"right45 right135 left135 left45 right90 left90 back".split(" ")){
 i++;
 var im=ImageIO.read(new File("../skeleton-v2/art/"+n+".png"));
 if(i<4){
 var h=im.createGraphics();h.setComposite(AlphaComposite.Src);
 h.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 int[] src={166,702,1304,1863},src2={305,857,1462,2009},dst={438,440,462,467},dst2={522,527,552,553};
 for(int y=1427;y<1555;y++){
 double t=Math.min(1,Math.max(0,(y-1420)/90.)),v=500+(y-1407)*1.39;
 double a=dst[i]+new int[]{-4,-1,2,-2}[i]*t,b=dst2[i]+new int[]{2,-2,1,4}[i]*t;
 double s=(b-a)/(src2[i]-src[i]);
 for(int m=0;m<3;m++){
 double scale=m==1?s:.64*(1-t)+s*t;
 int x1=m==0?320:m==1?(int)a:(int)b,x2=m==0?(int)a:m==1?(int)b:670;
  for(int x=x1;x<x2;x++){
 double center=new int[]{515,491,501,477}[i];
 double dv=(i==0||i==3?3:12)*Math.exp(-Math.pow((x-center)/22.,2));
 dv+=(i==3?8:i==0?5:0)*Math.exp(-Math.pow((x-(i==3?564:428))/20.,2));double lateral=(i==0||i==3?(i==0?12:-12)*Math.exp(-Math.pow((x-center)/38.,2))*t:0);double vv=v+(y-1423)*.027-dv*Math.pow(t,2);
 if(y<1433 && (im.getRGB(x,y)>>>24)>100 && ((im.getRGB(x,y)>>16)&255)<(im.getRGB(x,y)&255)+12)continue;  // Match widths of each ankle independently before the instep.
 double[] in=new double[][]{{417,459,503,544},{419,458,508,548},{440,481,533,574},{445,486,533,575}}[i];
 double[] out=new double[][]{{417,460,499,545},{418,463,505,550},{440,484,529,574},{443,490,530,574}}[i];
 int l=x<out[1]?0:x<out[2]?1:2;
 double weight=Math.max(0,1-(y-1427)/30.);
 lateral+=(x-in[l]-(x-out[l])*(in[l+1]-in[l])/(out[l+1]-out[l]))*weight*weight;
 h.setClip(x,y,1,1);
 h.drawImage(feet,new java.awt.geom.AffineTransform(scale,0,0,1,(m==2?b:a)-(m==2?src2[i]:src[i])*scale+lateral,y-vv),null);}
 }}
 if(i==1||i==2){
 for(int y=62;y<330;y++){
 double t=Math.max(0,Math.min(1,(y-248)/81.)),scale=.375-.022*t,mid=i==1?439:1332;
 double x=i==1?490-4*t:503+t;
 h.setClip(335,y,322,1);
 h.drawImage(heads,new java.awt.geom.AffineTransform(scale,0,0,.402,x-scale*mid,87-31*.402),null);
 }}
 h.dispose();}
 if(i==1||i==2||i==6){
 var hand=new BufferedImage(176,264,2);var aa=hand.createGraphics();aa.drawImage(ImageIO.read(new File("hand.png")).getScaledInstance(176,264,Image.SCALE_AREA_AVERAGING),0,0,null);aa.dispose();
 var g=im.createGraphics();g.setComposite(AlphaComposite.Src);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 for(int sign:new int[]{1,-1}){
 if(i==1&&sign<0||i==2&&sign>0)continue;
 for(int y=800;y<947;y++){
 double t=Math.min(1,(y-800)/50.),u=Math.max(0,(y-850)/90.);
 double scale=i==6?.18-.035*t:.128+.025*t;
 double x=i==6?313-16*t+6*u:367-1*t-2*u;
 x-=Math.max(0,1-(y-800)/10.)*(i==6?1:1.5);int edge=339;
 if(i!=6){
 edge=396;
 for(;edge>340;edge--){
 int p=im.getRGB(sign==1?edge:992-edge,y);
 if(p>=0||((p>>16)&255)>(p&255)+16)break;
 }
 edge++;
 }
 g.setClip(sign==1?260:993-edge,y,edge-260,1);
 g.drawImage(hand,new java.awt.geom.AffineTransform(sign*scale*1024/176,0,0,.13*1024/176,496+sign*(x-496-465*scale),800-395*.13),null);
 }}
 g.dispose();
 }
 ImageIO.write(im,"png",new File("art/"+n+".png"));
 }}}
