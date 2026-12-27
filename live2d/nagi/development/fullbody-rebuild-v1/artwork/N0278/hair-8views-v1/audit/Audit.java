import java.io.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
public class Audit{
 static int W=640,H=1024;
 static String[] dirs={"front","right45","right90","right135","back","left135","left90","left45"}, labels={"正面","右前45°","右側面","右後45°","背面","左後45°","左側面","左前45°"},layers={"ref","bare","bangs","side","back"},names={"基準原画","髪なし","前髪のみ","横髪のみ","後ろ髪のみ","重ね合わせ","位置合わせ後"};
 static String[] refs={"../../../../../nagi-fullbody-new-art-v3/art/idle.png","../../../../../fullbody-rebuild-v1/artwork/N0278/v3/idle-right45.png","../../../../../fullbody-rebuild-v1/artwork/N0278/v5/idle-right90.png","../../../../../nagi-fullbody-new-art-v3-phase-3-v1/psd-arm-fold/preview/frame-audit/arms/idle-8views/back-right.png","../../../../../nagi-fullbody-new-art-v3-phase-3-v1/psd-arm-fold/preview/frame-audit/arms/idle-8views/back.png","../../../../../nagi-fullbody-new-art-v3-phase-3-v1/psd-arm-fold/preview/frame-audit/arms/idle-8views/back-left.png","../../../../../fullbody-rebuild-v1/artwork/N0278/v5/idle-left90.png","../../../../../fullbody-rebuild-v1/artwork/N0278/v4/idle-left45.png"};
 static int[] box(BufferedImage m,int y0,int y1){
 int l=m.getWidth(),r=-1,t=m.getHeight(),b=-1;
 for(int y=y0;y<y1;y++)for(int x=0;x<m.getWidth();x++)if((m.getRGB(x,y)>>>24)>170){l=min(x,l);r=max(x,r);t=min(t,y);b=max(y,b);}
 return new int[]{l,t,r,b};}
 static BufferedImage read(int i,int j)throws Exception{
 var m=ImageIO.read(new File(j==0?refs[i]:"../"+layers[j]+"/"+dirs[i]+".png"));if(j!=0||i==0)return m;
 var z=box(m,0,m.getHeight());double k=930./(z[3]-z[1]+1);
 var o=new BufferedImage(W,H,2);var g=o.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);g.translate(320,982);g.scale(k,k);g.translate(-(z[0]+z[2])/2,-z[3]-1);g.drawImage(m,0,0,null);g.dispose();return o;}
 static Graphics2D page(BufferedImage o){var g=o.createGraphics();g.setColor(new Color(0xe8eff7));g.fillRect(0,0,o.getWidth(),o.getHeight());g.setFont(new Font("Meiryo",1,14));g.setColor(new Color(0x163350));g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);return g;}
 static void grid()throws Exception{
 for(int k=0;k<2;k++){
 var out=new BufferedImage(1500,1250,1);var g=page(out);
 for(int i=0;i<4;i++)for(int j=0;j<5;j++){
 int d=new int[]{0,1,2,7,6,3,4,5}[4*k+i],a=300*j,b=312*i;
 var m=read(d,j);g.setColor(new Color(0x163350));g.drawString(labels[d]+" "+names[j],a+50,b+18);g.drawImage(m,a,b+26,a+300,b+311,220,50,420,240,null);
 for(int y=80;y<=220;y+=10){int v=b+26+(y-50)*3/2;g.setColor(new Color(0,100,120,y%20==0?72:30));g.drawLine(a+25,v,a+292,v);if(y%20==0){g.setColor(Color.DARK_GRAY);g.drawString(""+y,a,v+4);}}
 for(int x=260;x<=400;x+=20){int u=a+(x-220)*3/2;g.setColor(new Color(0,100,120,48));g.drawLine(u,b+38,u,b+310);g.setColor(Color.DARK_GRAY);g.drawString(""+x,u-12,b+36);}
 }g.dispose();ImageIO.write(out,"png",new File("grid"+k+".png"));}
 }
 static void waistgrid()throws Exception{
 var out=new BufferedImage(1200,1080,1);var g=page(out);
 for(int i=0;i<8;i++)for(int j=0;j<2;j++){
 var m=read(i,j==0?0:4);int a=i%4*300,b=i/4*540+j*270;
 g.drawImage(m,a,b,a+300,b+270,170,220,470,490,null);
 for(int x=200;x<=440;x+=40){g.setColor(new Color(0,180,220,90));g.drawLine(a+x-170,b,a+x-170,b+270);g.setColor(Color.BLACK);g.drawString(""+x,a+x-180,b+20);}
 for(int y=300;y<=480;y+=20){g.setColor(new Color(0,180,220,90));g.drawLine(a+30,b+y-220,a+300,b+y-220);g.setColor(Color.BLACK);g.drawString(""+y,a,b+y-218);}
 }
 save(out,"waist");} static int[][][] pt=new int[8][5][18];
 static int[] order={0,1,2,5,6,7,4,3};
 static void marks()throws Exception{
 for(String line:Files.readAllLines(Path.of("marks.txt"))){
 int[] a=Arrays.stream(line.split(" ")).mapToInt(Integer::parseInt).toArray();
 if(a.length!=20)throw new Error(line);
 int i=a[0],j=a[1];for(int k=0;k<18;k++){
 int x=a[k+2];if(x==0)continue;
 pt[i][j][k]=(int)round(k%2==0||k==17?220+(x-j*300)/1.5:50+(x-order[i]%4*312-26)/1.5);
 }}}
 static int[] shift(int i,int j){
 if(j<=1)return new int[]{0,0}; int[] a=pt[i][1],b=pt[i][j];double x=0,y=0,n=0;
 for(int k:new int[]{0,2,6,10,12,14})if(a[k]>0&&b[k]>0){
 x+=a[k]-b[k];y+=a[k+1]-b[k+1];n++;}
 return n==0?new int[]{0,0}:new int[]{(int)round(x/n),(int)round(y/n)};}
 static boolean skin(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return (c>>>24)>125&&r>150&&r>b+14&&r>g+8;}
 static boolean dark(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return (c>>>24)>125&&r<145&&g<145&&b>r+5&&b>=g+5&&g<r+17;}
 static int[] span(BufferedImage m,int y,int type){
 int l=W,r=-1,n=0;
 for(int x=0;x<W;x++){int c=m.getRGB(x,y);
 if((type==0?(c>>>24)>140:type==1?skin(c):type==2?dark(c):(c>>>24)>150&&(c>>16&255)>120&&!skin(c))){
 l=min(l,x);r=x;n++;}}
 return new int[]{l,r,n,r-l+1};}
 static int first(BufferedImage m,int type,int t,int b,int min){
 for(int y=t;y<b;y++)if(span(m,y,type)[2]>=min)return y;return 0;}
 static int last(BufferedImage m,int type,int t,int b,int min){
 for(int y=b-1;y>=t;y--)if(span(m,y,type)[2]>=min)return y;return 0;}
 static int mid(BufferedImage m,int y){int[]z=span(m,y,0);return(z[0]+z[1])/2;}
 static int waist(BufferedImage m,int i){
 if(i>=3&&i<=5)return 0;
 int cx=mid(m,420);
 for(int y=340;y<446;y++){int n=0;for(int x=cx-24;x<cx+24;x++)if(dark(m.getRGB(x,y)))n++;if(n>=31)return y;}return 0;}
 // Local coordinates in each 300 x 270 waist chart, ordered from above the waist down.
 static int[][] limits={
 {360,72,230,385,53,246,455,40,258},
 {360,84,243,380,82,245,387,80,96,450,60,77,463,59,63},
 {360,40,225,379,40,218,388,40,135,431,47,121,464,82,105,474,95,96},
 {360,10,200,380,10,176,398,14,171,430,20,170,447,62,155,463,105,126},
 {360,60,237,422,61,236,444,72,229,459,105,203,474,150,161},
 {360,45,265,381,130,257,410,143,255,440,150,240,456,180,218,466,195,197},
 {360,58,270,383,158,265,430,171,256,450,190,230,463,199,210},
 {360,48,286,385,60,291,391,222,295,440,242,285,462,247,263,473,250,251}};
 static boolean lower(int i,int j,int x,int y){
 if(y<360)return true;
 if(j==3)return y<380;
 if(i==0&&y>=385)return x<225||x>418;
 int[] a=limits[i];x-=170;
 for(int k=3;k<a.length;k+=3)if(y<=a[k]){
 double w=(y-a[k-3])/(double)(a[k]-a[k-3]);
 return x>=(1-w)*a[k-2]+w*a[k+1]&&x<=(1-w)*a[k-1]+w*a[k+2];}
 return false;}
 static boolean[] mask(BufferedImage m,int i,int j){
 int maxY=j==2?201:j==3?380:475;
 boolean[] p=new boolean[W*H],res=p.clone();
 int[] a=pt[i][j];
 for(int y=30;y<maxY;y++)for(int x=130;x<510;x++){
 int c=m.getRGB(x,y);if(!dark(c))continue;
 boolean skip=false;
 for(int k:new int[]{0,2})if(a[k]>0&&abs(x-a[k])<=15&&y>=a[k+1]-6&&y<=a[k+1]+8)skip=true;
 if(y>365&&(i<=2||i>=6)&&abs(x-mid(m,420))<(i==0?66:i==1||i==7?59:44))skip=true;
 if(!skip)p[y*W+x]=true;
 }
 int[] q=new int[W*H];
 for(int z=0;z<p.length;z++)if(p[z]){
 int n=1,t=H,b=0;q[0]=z;p[z]=false;
 for(int k=0;k<n;k++){int w=q[k];t=min(t,w/W);b=max(b,w/W);
 for(int d:new int[]{-1,1,-W,W,W-1,W+1,-W-1,-W+1})if(p[w+d]){q[n++]=w+d;p[w+d]=false;}}
 if(n>80&&(t<155&&b-t>12||t<240&&b-t>48||j==0&&t<357&&b-t>55))for(int k=0;k<n;k++)res[q[k]]=true;}
 return res;}
 static void face(PrintWriter log,BufferedImage m,int i,int j){
 int[] a=pt[i][j],s=shift(i,j);int[] z=box(m,0,H);
 log.print(dirs[i]+","+layers[j]);for(int x:a)log.print(","+(x==0?"":x));
 int[] neck=span(m,215,1);int[] shirt=span(m,260,3);
 int h=last(m,2,520,625,15),sock=first(m,2,680,819,10);
 int sh=first(m,3,218,269,28);
 int cuff=last(m,3,470,550,13);
 int[] scores={neck[2]>0?neck[3]:0,sh,shirt[2]>0?shirt[3]:0,waist(m,i),h,cuff,sock,z[1],z[3],z[2]-z[0]+1,mid(m,800),s[0],s[1]};
 for(int k=0;k<scores.length;k++)log.print(","+(scores[k]==0&&k<11?"":scores[k]+""));log.println();}
 static void put(BufferedImage out,BufferedImage src,boolean[] m,boolean[] all,int[] v){
 for(int k=0;k<m.length;k++)if(m[k]){int x=k%W,y=k/W;out.setRGB(x+v[0],y+v[1],src.getRGB(x,y));all[k+v[1]*W+v[0]]=true;}}
 static int norm(int c,int d){return abs((c>>16&255)-(d>>16&255))+abs((c>>8&255)-(d>>8&255))+abs((c&255)-(d&255));}
 static void compare(PrintWriter f,String name,BufferedImage ref,BufferedImage test,boolean[] a,boolean[] b,String zone,int top,int bottom){
 int miss=0,extra=0,common=0,c=0;
 for(int n=W*top;n<W*bottom;n++)if(a[n]&&b[n]){common++;c+=norm(ref.getRGB(n%W,n/W),test.getRGB(n%W,n/W));}else if(a[n])miss++;else if(b[n])extra++;
 f.printf(Locale.ROOT,"%s,%s,%d,%d,%d,%.2f,%.2f%n",name,zone,miss,extra,common,100.*common/max(1,common+miss+extra),c/3./max(1,common));}
 static void save(BufferedImage m,String s)throws Exception{ImageIO.write(m,"png",new File(s+".png"));}
 static void run()throws Exception{
 marks();Files.createDirectories(Path.of("angles"));
 try(var f=new PrintWriter("features.csv");var h=new PrintWriter("hair.csv");var z=new PrintWriter("overlap.csv")){
 f.println("angle,layer,eye1X,eye1Y,eye2X,eye2Y,browX,browY,noseX,noseY,mouthX,mouthY,ear1X,ear1Y,ear2X,ear2Y,chinX,chinY,faceL175,faceR175,skinWidth215,shirtStart,shirtSpan260,waist,hem,cuff,sock,top,sole,width,lowerCenter,dx,dy");
 h.println("angle,layer,pixels,x0,y0,x1,y1,medianR,medianG,medianB,visibleInRefPercent");
 z.println("angle,mode,zone,missing,extra,common,iouPercent,rgbMAE");
 var heads=new BufferedImage(7*214,8*210+40,1);var g=page(heads);
 var bodies=new BufferedImage(7*182,8*450+40,1);var bg=page(bodies);
 for(int i=0;i<8;i++){
 var m=new BufferedImage[8];var masks=new boolean[8][];
 for(int j=0;j<5;j++){
 m[j]=read(i,j);face(f,m[j],i,j);
 if(j==1)continue;
 masks[j]=mask(m[j],i,j);int n=0,c=0,l=W,r=0,t=H,b=0;int[][] colors=new int[3][256];
 for(int k=0;k<W*H;k++)if(masks[j][k]){
 int x=k%W,y=k/W;int rgb=m[j].getRGB(x,y);n++;if(masks[0][k])c++;
 l=min(l,x);r=max(r,x);t=min(t,y);b=max(b,y);
 for(int u=0;u<3;u++)colors[u][rgb>>(16-8*u)&255]++;}
 h.print(dirs[i]+","+layers[j]+","+n+","+l+","+t+","+r+","+b);
 for(int[] bins:colors){int a=0,p=0;while(p<255&&(a+=bins[p])<n/2)p++;h.print(","+p);}
 h.printf(Locale.ROOT,",%.2f%n",100.*c/max(1,n));}
 for(int j=5;j<8;j++){
 m[j]=read(i,1);if(j==7){m[j]=new BufferedImage(W,H,2);var s=m[j].createGraphics();s.drawImage(m[1],mid(m[0],800)-mid(m[1],800),0,null);s.dispose();}masks[j]=new boolean[W*H];
 for(int k:(i>=3&&i<=5?new int[]{2,3,4}:new int[]{4,3,2}))put(m[j],m[k],masks[k],masks[j],j==5?new int[]{0,0}:j==6?shift(i,k):new int[]{mid(m[0],800)-mid(m[k],800),0});
 save(m[j],"angles/"+dirs[i]+new String[]{"-raw","-aligned","-legs"}[j-5]);
 String key=dirs[i]+","+(j==5?"raw":j==6?"aligned":"legs");
 compare(z,key,m[0],m[j],masks[0],masks[j],"head",30,210);
 compare(z,key,m[0],m[j],masks[0],masks[j],"long",210,360);
 }
 var plate=new BufferedImage(7*230,765,1);var u=page(plate);
 for(int j=0;j<7;j++){
 int x=j*214,y=i*210+40;
 g.drawString(names[j],x+42,24);bg.drawString(names[j],j*182+30,24);
 g.drawImage(m[j],x,y,x+213,y+209,213,28,426,237,null);
 g.drawString(labels[i],x+4,y+16);
 bg.drawImage(m[j],j*182,i*450+40,j*182+181,i*450+489,114,0,526,1024,null);
 bg.drawString(labels[i],j*182+5,i*450+57);
 u.drawString(labels[i]+"  "+names[j],j*230+12,23);
 u.drawImage(m[j],j*230,35,j*230+228,263,206,22,434,250,null);
 u.drawImage(m[j],j*230,276,j*230+228,761,79,0,561,1024,null);
 }
 save(plate,"angles/"+dirs[i]);
 var diff=new BufferedImage(1440,468,1);var p=page(diff);
 for(int j=0;j<3;j++){
 p.drawString(j==2?"下腿基準":names[5+j],j*360+12,22);for(int y=30;y<462;y++)for(int x=140;x<500;x++){
 int k=y*W+x;
 if(masks[0][k]||masks[5+j][k])diff.setRGB(j*360+x-140,y,masks[0][k]?(masks[5+j][k]?0x42405e:0xd47b27):0x048372);
 }}
 p.drawString("基準原画",1095,22);p.drawImage(m[0],1080,30,1440,462,140,30,500,462,null);save(diff,"angles/"+dirs[i]+"-diff");
 }
 save(heads,"heads");save(bodies,"bodies");}}
 public static void main(String[]args)throws Exception{grid();waistgrid();run();}
}
