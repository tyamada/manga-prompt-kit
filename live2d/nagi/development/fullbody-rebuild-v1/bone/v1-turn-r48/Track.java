package fresh;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Track extends Fringe{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));var ff=dir.resolve("fringe");
 var keys=new java.util.ArrayList<Integer>();
 for(int i=0;i<=96;i++)if(rows.get(i+1).endsWith(",0"))keys.add(i*2);
 try(var out=new PrintWriter(ff.resolve("exposure.csv").toFile())){
 out.println("half,ref,dx47,dx48,skinGapPixels,miss47,miss48,sharedPixels,sharedMiss48,sharedShifted,shaftGapRows,shaftMiss47,shaftMiss48,outsideChanges,alphaDrop");
 BufferedImage sheet=new BufferedImage(1092,6*196,1);var g=sheet.createGraphics();
 g.setFont(new Font("Meiryo",1,15));g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 int row=0;
 for(int k=0;k<=192;k++){
 int ii=0;for(int j=1;j<keys.size();j++)if(abs(keys.get(j)-k)<abs(keys.get(ii)-k))ii=j;
 var ref=rows.get(1+keys.get(ii)/2).split(",")[2];var art=read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile());
 var old=frame(47,k);var now=frame(48,k);int[] a=marks[ii];
 var ra=new Shape(art);var ro=new Shape(old);var rn=new Shape(now);
 int d0=ro.core(a)-ra.core(a),d1=rn.core(a)-ra.core(a);
 int gap=0,m0=0,m1=0,common=0,closed=0,moved=0,outside=0,hole=0,n=0,ms0=0,ms1=0;
 boolean[] ha=Natural.mask(art),ho=Natural.mask(old);
 int[] p=old.getRGB(0,0,W,H,null,0,W),q=now.getRGB(0,0,W,H,null,0,W);
 for(int j=0;j<p.length;j++){
 if(p[j]==q[j])continue;
 if(j/W<154||j/W>308)outside++;
 if((p[j]>>>24)>200&&(q[j]>>>24)<100)hole++;}
 for(int y=157;y<=301;y++)for(int x=210;x<=565;x++){
 int j=x+W*y;
 if(flags(ha,j)==0||!Natural.clear(art.getRGB(x,y)))continue;
 gap++;
 if(!Natural.clear(p[j]))m0++;
 if(!Natural.clear(q[j]))m1++;
 if(!Natural.clear(p[j])||flags(ho,j)==0)continue;
 common++;if(Natural.clear(q[j]))continue;
 closed++;
 boolean found=false;for(int dx=-2;dx<=2;dx++)for(int dy=-2;dy<=2;dy++)if(dx*dx+dy*dy<=4&&Natural.clear(q[j+dx+dy*W]))found=true;
 if(found)moved++;
 }
 for(int y=198;y<=260;y++)for(int s=1;s<=3;s++){
 int l=axis(a,s,y),r=axis(a,s+1,y);
 if(!open(art,l,r,y))continue;
 n++;if(!open(old,l+d0,r+d0,y))ms0++;if(!open(now,l+d1,r+d1,y))ms1++;
 }
 out.println(k+","+ref+","+d0+","+d1+","+gap+","+m0+","+m1+","+common+","+closed+","+moved+","+n+","+ms0+","+ms1+","+outside+","+hole);
 if(k==28||k==46||k==64||k==100||k==144||k==188){
 int col=0;
 for(var img:new BufferedImage[]{art,old,now}){
 int x=364*col,y=row*196;
 g.setColor(new Color(0x152941));g.fillRect(x,y,364,196);g.setColor(Color.WHITE);
 g.drawString(new String[]{"原画  "+ref,"改訂47","改訂48"}[col]+"     "+String.format("%.3f 秒",(col==0?keys.get(ii):k)/60.),x+15,y+20);
 g.drawImage(img.getSubimage(207,143,360,165),x+2,y+28,null);col++;}
 row++;}
 }
 g.dispose();ImageIO.write(sheet,"png",ff.resolve("highlights.png").toFile());
 }}
 static boolean open(BufferedImage b,int x,int r,int y){
 int run=0;for(int u=x;u<=r;u++){if(light(b.getRGB(u,y)))run++;else run=0;if(run>=3)return true;}return false;
 }
}
