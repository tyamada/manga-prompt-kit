package fresh;
import java.io.*;
import java.util.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
import static java.lang.Math.*;
public class Audit {
 static int W=780,H=933;
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static boolean skin(int c){return (c>>>24)>120&&(c>>16&255)>146&&(c>>16&255)>(c&255)+8;}
 static int flags(boolean[] h,int j){
 if(j<9*(W+1)||j>=h.length-9*(W+1)||h[j])return 0;int mask=0;
 for(int d=-1;d<=1;d++){
 int k=1+d*W;boolean a=false,b=false;
 for(int t=1;t<=9;t++){a|=h[j+t*k];b|=h[j-t*k];}
 if(a&&b)mask|=1<<(d+1);}
 return mask;}
 static int zone(int x,int y){
 if(y<185||y<325&&x>=260&&x<520)return 0;
 if(y<432&&x>=172&&x<608)return 1;
 if(y>=432&&x>=185&&x<595)return 2;
 return 3;}
 static String[] parts={"bangs","short","long","back","all"};
 static boolean enclosed(int[] a,int i){
 if((a[i]>>>24)>=100)return false;
 for(int d:new int[]{1,-1,W,-W}){boolean filled=false;for(int k=1;k<=9;k++)if((a[i+k*d]>>>24)>=100){filled=true;break;}if(!filled)return false;}
 return true;}
 static double[][] sample(BufferedImage art,BufferedImage live,BufferedImage diff){
 int[] a=art.getRGB(0,0,W,H,null,0,W),b=live.getRGB(0,0,W,H,null,0,W);
 boolean[] h=new boolean[a.length],k=h.clone();
 for(int i=0;i<h.length;i++){h[i]=hair(a[i]);k[i]=hair(b[i]);}
 double[][] out=new double[5][16];
 for(int y=10;y<H-10;y++){
 int la=W,lb=W,ra=-1,rb=-1;
 for(int x=10;x<W-10;x++){
 int j=y*W+x,c=a[j],v=b[j];boolean s=skin(c),t=skin(v);
 if(h[j]){la=min(la,x);ra=x;}if(k[j]){lb=min(lb,x);rb=x;}
 int f=flags(h,j),g=flags(k,j);
 boolean hole=enclosed(b,j)&&g!=0;
 int z=zone(x,y);
 var q=out[z];
 if(h[j]!=k[j])q[0]++;
 if(s!=t)q[1]++;
 if(f!=0)q[2]++;
 if(g!=0)q[3]++;
 if(f!=0&&(f&2)==0)q[4]++;
 if(g!=0&&(g&2)==0)q[5]++;
 if((f!=0)!=(g!=0))q[6]++;
 if(hole)q[7]++;
 if(y>747&&f!=0)q[8]++;
 if(y>747&&g!=0)q[9]++;
 if(s)q[10]++;if(t)q[11]++;
 if(h[j]||k[j]){
 int alpha=v>>>24;
 for(int p=0;p<24;p+=8)q[12]+=abs((c>>p&255)-((v>>p&255)*alpha+(0xf2f6fa>>p&255)*(255-alpha))/255.);
 q[13]+=3;}
 if(diff!=null)diff.setRGB(x,y,hole?0xff253a:s!=t?(s?0x0dc5fb:0xff9324):h[j]!=k[j]?(h[j]?0xe65899:0x00b491):g!=0?0xdfc432:0xeeeeee-((255-(c>>8&255))/3)*65793);
 }
 if(ra>=0&&rb>=0){out[4][14]+=abs(la-lb)+abs(ra-rb);out[4][15]+=2;}
 }
 for(int l=0;l<4;l++)for(int j=0;j<14;j++)out[4][j]+=out[l][j];
 return out;}
 public static void main(String[] args)throws Exception{
 var root=Path.of(args[0]);var rows=Files.readAllLines(root.resolve("frames.csv"));Files.createDirectories(root.resolve("cuts"));
 try(var log=new PrintWriter(root.resolve("audit.csv").toFile())){
 log.println("frame,time,art,offset,rev,zone,hairXor,skinXor,slotsArt,slotsLive,diagArt,diagLive,slotsXor,clearInside,tipsArt,tipsLive,skinArt,skinLive,mae,edge");
 for(int i=0;i<97;i++){
 var r=rows.get(i+1).split(",");var art=ImageIO.read(root.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile());
 var diff=new BufferedImage(W,H,1);
 var panel=new BufferedImage(1560,468,1);var g=panel.createGraphics();g.setColor(new java.awt.Color(0xf2f6fa));g.fillRect(0,0,1560,468);
 g.drawImage(art,0,0,390,467,null);
 for(int rev=43;rev<=44;rev++){
 var live=ImageIO.read(new File(rev==43?System.getProperty("prior"):".","ZoomHair"+(398+i)+".png"));
 var v=sample(art,live,rev==44?diff:null);
 g.drawImage(live,(rev-42)*390,0,390,467,null);
 for(int j=0;j<5;j++){
 var q=v[j];log.print(i+","+r[1]+","+r[2]+","+r[3]+","+rev+","+parts[j]);
 for(int l=0;l<12;l++)log.printf(Locale.ROOT,",%.3f",q[l]/9.);
 log.printf(Locale.ROOT,",%.3f,",q[12]/max(1,q[13]));if(j==4)log.printf(Locale.ROOT,"%.4f",q[14]/q[15]/3);log.println();
 }}
 g.drawImage(diff,1170,0,390,467,null);g.dispose();
 ImageIO.write(panel,"png",root.resolve("cuts/"+i+".png").toFile());
 }}
 }
}
