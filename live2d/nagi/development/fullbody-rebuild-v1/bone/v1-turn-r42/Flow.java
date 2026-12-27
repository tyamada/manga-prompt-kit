package fresh;
import javax.imageio.ImageIO;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import static java.lang.Math.*;
class Flow extends Audit {
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));
 int[][] last=new int[2][];
 var panel=new BufferedImage(1110,8*137,1);var g=panel.createGraphics();
 g.setColor(new Color(240,245,250));g.fillRect(0,0,1110,1096);g.setFont(new Font("Meiryo",1,16));
 try(var out=new PrintWriter(dir.resolve("flow.csv").toFile())){
 out.println("frame,seconds,rev,forkStep,rootStep,isolatedArea,skin496,skin497");
 for(int i=0;i<97;i++){
 var r=rows.get(i+1).split(",");
 int l=java.util.List.of(15,23,32,33,34,35,64,72).indexOf(i);
 for(int k=-1;k<2;k++){
 if(k<0&&l<0)continue;
 var im=ImageIO.read(k<0?dir.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile():new File((k==0?"ZoomOld":"Zoom")+"Hair"+r[0]+".png"));
 if(l>=0){
 int x=(k+1)*370,y=l*137,u=i==15?320:i==64?496:397,v=i==15?193:i==64?163:66;
 int w=i==15||i==64?34:171,h=w/3;
 g.drawImage(im,x+6,y+22,x+364,y+136,u-w,v-h,u+w,v+h,null);g.setColor(new Color(25,46,68));
 g.drawString(r[1]+"s   "+(k<0?"原画 "+r[2]:"改訂"+(41+k)),x+9,y+17);}
 if(k<0)continue;
 int[] a=im.getRGB(0,0,W,H,null,0,W);double[] sum=new double[2];
 if(i>0)for(int y=12;y<180;y++)for(int x=310;x<530;x++){
 int j=y*W+x;for(int b=0;b<24;b+=8)sum[y<82?0:1]+=abs((a[j]>>b&255)-(last[k][j]>>b&255));}
 out.println(i+","+r[1]+","+(41+k)+","+sum[0]/46200+","+sum[1]/64680+","+Forehead.measure(a)[3]+","+skin(a[163*W+496])+","+skin(a[163*W+497]));
 last[k]=a;
 }}}
 g.dispose();ImageIO.write(panel,"png",dir.resolve("flow.png").toFile());
 }}
