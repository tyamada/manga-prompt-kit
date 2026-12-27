package fresh;
import java.io.*;
import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class ShortLocks extends Audit {
 static boolean boundary(boolean[] h,int j){return h[j]&&(!h[j-1]||!h[j+1]||!h[j-W]||!h[j+W]);}
 static double nearest(boolean[] h,int j){
 int best=900;
 for(int y=-29;y<=29;y++)if(y*y<best)for(int x=-29;x<=29;x++){
 int q=y*y+x*x;if(q<best&&boundary(h,j+x+W*y))best=q;}
 return sqrt(best)/3;}
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));
 var index=new java.util.HashMap<String,Double>();
 for(var s:Files.readAllLines(dir.resolve("../v1-turn-r13/hair-art/frames.csv"))){
 var a=s.split(",");if(a[5].startsWith("short"))index.put(a[0]+a[5],Double.valueOf(a[7]));}
 var panel=new BufferedImage(1080,4*225,1);var g=panel.createGraphics();g.setColor(new Color(242,246,250));g.fillRect(0,0,1080,900);
 g.setFont(new Font("Meiryo",1,15));
 try(var out=new PrintWriter(dir.resolve("short-contour.csv").toFile())){
 out.println("frame,time,art,offset,screenSide,rev,x0,edgeDistance,maskXor,rootXor,earXor,endXor,changedFrom40");
 for(int i=0;i<97;i++){
 var r=rows.get(i+1).split(",");int t=i+Integer.parseInt(r[3]);
 var pics=new BufferedImage[]{ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile()),ImageIO.read(new File("ZoomOldHair"+r[0]+".png")),ImageIO.read(new File("ZoomHair"+r[0]+".png"))};
 var h=new boolean[3][W*H];for(int k=0;k<3;k++)for(int j=W*190;j<W*465;j++)h[k][j]=hair(pics[k].getRGB(j%W,j/W));
 for(int side=0;side<2;side++){
 int sign=side==0?-1:1;
 int cx=(int)round(390+3*index.get(t+(side==0?"shortL":"shortR")))+sign*10;
 int x0=cx-72;
 for(int k=1;k<=2;k++){
 double sum=0;int n=0,changed=0;int[] shape=new int[3];
 for(int y=231;y<411;y++)for(int x=x0;x<x0+144;x++){
 int j=y*W+x;
 if(boundary(h[0],j)){sum+=nearest(h[k],j);n++;}
 if(boundary(h[k],j)){sum+=nearest(h[0],j);n++;}
 if(h[0][j]!=h[k][j])shape[(y-231)/60]++;
 if(pics[1].getRGB(x,y)!=pics[k].getRGB(x,y))changed++;
 }
 out.printf(java.util.Locale.ROOT,"%d,%s,%s,%s,%s,%d,%d,%.4f,%.3f,%.3f,%.3f,%.3f,%d%n",i,r[1],r[2],r[3],side==0?"L":"R",39+k,x0,sum/n,(shape[0]+shape[1]+shape[2])/9.,shape[0]/9.,shape[1]/9.,shape[2]/9.,changed);
 }
 int line=(args.length>1?java.util.List.of(32,35,66,94):java.util.List.of(0,23,48,72)).indexOf(i);if(line<0)continue;
 int y=line*225;
 for(int k=0;k<3;k++){
 int x=side*540+k*180;g.setColor(new Color(25,46,68));
 g.drawString(r[1]+"s "+(side==0?"左 ":"右 ")+new String[]{"原画","改訂40","改訂41"}[k],x+8,y+20);
 g.drawImage(pics[k],x+3,y+28,x+177,y+220,x0-15,225,x0+159,417,null);}
 }}}
 g.dispose();ImageIO.write(panel,"png",dir.resolve(args.length>1?"short-check.png":"short-locks.png").toFile());
 }}
