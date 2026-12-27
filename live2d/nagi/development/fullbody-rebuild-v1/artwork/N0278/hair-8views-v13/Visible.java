import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
class Visible extends Locks {
 static BufferedImage render(BufferedImage[] p,int i,int dx){
 var out=blank();var g=out.createGraphics();
 for(int k:i>=3&&i<=5?new int[]{1,2,3,4}:new int[]{1,4,3,2})g.drawImage(p[k],k==3?dx:0,0,null);
 g.dispose();return out;}
 public static void main(String[] a)throws Exception{
 try(var log=new PrintWriter(new File(root,"skin.csv"))){
 log.println("view,version,dx,stillSkin,visibleSkin,newSkin,hiddenSkin,horizontal,diagonal,either,lowerTips,lightSlots,localSlots,localGain,lowX,lowY,highX,highY");
 for(int i=0;i<8;i++){
 var ref=read(i,0);var board=new BufferedImage(960,680,1);var g=page(board);
 for(int v=12;v<=13;v++){
 var p=new BufferedImage[5];
 for(int k=1;k<=4;k++){String path=(k==1?"":"layers/")+layers[k];
 p[k]=v==12?old(i,path):ImageIO.read(new File(root,path+"/"+dirs[i]+".png"));}
 var still=render(p,i,0);
 for(int dx=-4;dx<=4;dx++){
 var m=render(p,i,dx);int loc=0,localGain=0,slots=0,start=0,end=0,gain=0,loss=0,h=0,d=0,both=0,tips=0,l=440,r=0,t=405,b=0;
 for(int y=65;y<405;y++)for(int x=200;x<440;x++){
 boolean s=skin(still.getRGB(x,y)),z=skin(m.getRGB(x,y));
 boolean focus=i==7&&x>=297&&x<375&&y>=253&&y<357||i==3&&x>=365&&x<440&&y>=253&&y<357||i==6&&x>=288&&x<=318&&y>=145&&y<192; if(focus&&z&&!s)localGain++;if(s)start++;if(z)end++;
 if(z&&!s){gain++;l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);}
 if(!z&&s)loss++;
 if(Math.abs(dx)==4){
 int c=m.getRGB(x,y);
 board.setRGB((v-12)*480+(dx==4?240:0)+x-200,y-65,z&&!s?0xff5900:s&&!z?0x00eaff:c>>>24<100?0xf0f3fa:c);
 board.setRGB((v-12)*480+(dx==4?240:0)+x-200,y-65+340,c>>>24<100?0xf0f3fa:c);}
 // Additional check on final composite without layer alpha cutoffs.
 if(dark(still.getRGB(x,y))&&!dark(m.getRGB(x,y))&&
 ((m.getRGB(x,y)>>>24)<100||((m.getRGB(x,y)>>8)&255)>145)){
 boolean gap=false;
 for(int j=-1;j<=1;j++){
 boolean L=false,R=false;
 for(int q=1;q<=3;q++){
 L|=dark(m.getRGB(x-q,y-q*j));R|=dark(m.getRGB(x+q,y+q*j));}
 gap|=L&&R;}
 if(gap){slots++;if(focus)loc++;}
 }
 if((p[3].getRGB(x,y)>>>24)<190||(p[3].getRGB(x-dx,y)>>>24)>100||covered(p,x,y)||!dark(ref.getRGB(x,y)))continue;
 boolean hor=false,diag=false;
 for(int j=-1;j<=1;j++){
 boolean left=false,right=false;
 for(int q=1;q<=3;q++)for(int k=2;k<=4;k++){
 int u=x-(k==3?dx:0);
 left|=dark(p[k].getRGB(u-q,y-q*j));right|=dark(p[k].getRGB(u+q,y+q*j));}
 if(left&&right){if(j==0)hor=true;else diag=true;}}
 if(hor)h++;if(diag)d++;if(hor||diag){both++;if(y>=340)tips++;}
 }
 log.println(dirs[i]+","+v+","+dx+","+start+","+end+","+gain+","+loss+","+h+","+d+","+both+","+tips+","+slots+","+loc+","+localGain+","+(gain==0?",,,":l+","+t+","+r+","+b));
 }}
 g.dispose();save(board,"skin/"+dirs[i]);
 }}}
}
