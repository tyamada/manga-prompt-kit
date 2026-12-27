package testhair;
import java.awt.image.*;
import java.io.*;
import java.util.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Scan { static String[] dirs=Motion.dirs;
 static boolean skin(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return (c>>>24)>125&&r>150&&r>b+14&&r>g+8;}
 static boolean dark(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return (c>>>24)>125&&r<145&&g<145&&b>r+5&&b>=g+5&&g<r+17;}
 static int col(int c){int z=0;for(int k=0;k<=16;k+=8)z|=(255-(255-(c>>k&255))*(c>>>24)/255)<<k;return z;}
 static int diff(int a,int b){int e=0;for(int k=0;k<=16;k+=8)e=max(e,abs((a>>k&255)-(b>>k&255)));return e;}
 static BufferedImage read(File dir,String f)throws Exception{return ImageIO.read(new File(dir,f+".png"));}
 static String[] modes={"swing","temple","both"};
 static boolean[] exterior(BufferedImage m){
 boolean[] ext=new boolean[640*1024];int[] q=new int[ext.length];int n=1;q[0]=0;ext[0]=true;
 for(int k=0;k<n;k++)for(int z:new int[]{-1,1,-640,640}){
 int u=q[k]+z;if(u<0||u>=ext.length||ext[u]||(m.getRGB(u%640,u/640)>>>24)>=100)continue;
 ext[u]=true;q[n++]=u;}
 return ext;}
 static void runScan(int i,PrintWriter log,PrintWriter pts)throws Exception{
 String v=dirs[i];File dir=new File(v),tmp=new File(System.getProperty("tempDir"),v);
 var old=new File("../hair-8views-v14");var still=read(tmp,"0_0");var ref=read(old,"stack/"+v);
 var side=read(old,"layers/side/"+v);var bare=read(old,"bare/"+v);
 int big=0,peak=0;long sum=0;
 for(int y=55;y<410;y++)for(int x=200;x<440;x++){int e=diff(col(ref.getRGB(x,y)),col(still.getRGB(x,y)));sum+=e;peak=max(peak,e);if(e>20)big++;}
 System.out.println(v+" still "+sum/85200.+" "+peak+" "+big);
 ImageIO.write(still,"png",new File(dir,"idle.png"));
 for(int mode=0;mode<3;mode++){
 var page=new BufferedImage(2160,710,1);var g=page.createGraphics();
 for(int value=-4;value<=4;value++){
 var m=value==0?still:read(tmp,mode+"_"+value);var ext=exterior(m);
 int ox=(value+4)*240;g.setColor(new java.awt.Color(0xe6edf6));g.fillRect(ox,0,240,710);
 for(int row=0;row<2;row++)g.drawImage(m,ox,row*355,ox+240,row*355+355,200,55,440,410,null);
 if(value==0)continue;
 int gain=0,loss=0,visible=0,base=0,h=0,d=0,all=0,natural=0,edge=0,hole=0,unclear=0,deep=0,tips=0,diagOnly=0,broad=0,cheek=0;
 for(int y=65;y<405;y++)for(int x=200;x<440;x++){
 int a=still.getRGB(x,y),b=m.getRGB(x,y),c=bare.getRGB(x,y);
 boolean sa=skin(a),sb=skin(b);
 if(sa)base++;if(sb)visible++;
 int mark=0;
 if(sa&&!sb){loss++;mark=0x10c4ec;}
 if(!sa&&sb){gain++;mark=0xff8720;if(y<190)cheek++;}
 boolean exposed=dark(a)&&!dark(b)&&(side.getRGB(x,y)>>>24)>=100&&((b>>>24)<100||(b>>8&255)>145);
 if(exposed){
 int flags=0;
 for(int j=-1;j<=1;j++){boolean L=false,R=false;
 for(int q=1;q<=3;q++){L|=dark(m.getRGB(x-q,y-q*j));R|=dark(m.getRGB(x+q,y+q*j));}
 if(L&&R)flags|=1<<(j+1);}
 boolean horiz=(flags&2)!=0,diag=(flags&5)!=0;
 boolean clear=(b>>>24)<100;
 boolean enclosed=clear&&!ext[y*640+x];
 boolean inside=true;
 for(int j=-3;j<=3;j++)for(int k=-3;k<=3;k++)if(j*j+k*k<=9&&(still.getRGB(x+j,y+k)>>>24)<150)inside=false;
 if(enclosed||clear&&inside){broad++;mark=0xff004d;}
 if(flags!=0){
 all++;if(y>=340)tips++;if(horiz)h++;if(diag)d++;if(diag&&!horiz)diagOnly++;
 String type;
 if(enclosed||clear&&inside){type=enclosed?"closed":"deep";hole++;mark=0xff004d;}
 else if(clear){type="edge";edge++;mark=0x8366ff;}
 else if((c>>>24)>200&&diff(col(c),col(b))<=24){
 type=sb?"skin":"base";natural++;mark=0x13aa7d;}
 else{type="check";unclear++;mark=0xf0bf00;}
 pts.println(v+","+modes[mode]+","+value+","+x+","+y+","+flags+","+type+","+(c>>>24)+","+(b>>>24));
 }else if(enclosed||clear&&inside)pts.println(v+","+modes[mode]+","+value+","+x+","+y+",0,wide,"+(c>>>24)+","+(b>>>24));
 }
 if(sa!=sb)mark=sa?0x10c4ec:0xff8720;
 if(mark!=0)page.setRGB(ox+x-200,y-65+365,mark);
 }
 log.println(v+","+modes[mode]+","+value+","+base+","+visible+","+gain+","+loss+","+cheek+","+h+","+d+","+diagOnly+","+all+","+tips+","+natural+","+edge+","+hole+","+unclear+","+broad);
 }
 g.dispose();ImageIO.write(page,"png",new File(dir,modes[mode]+".png"));}
 }
 public static void main(String[] args)throws Exception{
 try(var log=new PrintWriter("exposure.csv");var pts=new PrintWriter("points.csv")){
 log.println("view,mode,value,stillSkin,visibleSkin,gain,loss,gainAbove190,horizontal,diagonal,diagOnly,slots,tips,baseMatch,openEdge,void,review,totalVoid");
 pts.println("view,mode,value,x,y,directions,type,baseAlpha,alpha");
 for(int i=0;i<8;i++)runScan(i,log,pts);}
 }
}
