package fresh;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.awt.*;
import java.awt.image.BufferedImage;
import static java.lang.Math.*;
class Parting extends Audit{
 static BufferedImage get(File f)throws Exception{return ImageIO.read(f);}
 // At the first dark fork, use the local maximum of correlation to the resting crown.
 static double[] crest(int[] ref,int[] raw){
 double best=-2;int x0=0,y0=0;
 for(int x=326;x<=476;x++)for(int y=-8;y<=12;y+=2){
 double a=0,b=0,c=0,d=0,e=0,n=0;
 for(int v=13;v<=61;v+=3)for(int u=-37;u<=37;u+=2){
 double p=ref[v*W+397+u]>>8&255,q=raw[(y+v)*W+x+u]>>8&255;
 a+=p;b+=q;c+=p*p;d+=q*q;e+=p*q;n++;}
 double r=(n*e-a*b)/sqrt(max(1,(n*c-a*a)*(n*d-b*b)));
 if(r>best){best=r;x0=x;y0=y;}}
 return new double[]{x0,y0,best};
 }
 static boolean light(int p){return skin(p)&&(p>>8&255)>134;}
 static int[] apex(int[] im){
 for(int y=100;y<207;y++){
 for(int x=595;x>=320;x--){
 int j=W*y+x;if(!light(im[j])||!light(im[j-1])||!light(im[j-2]))continue;
 int connected=0;
 for(int u=-6;u<=6;u++)if(light(im[j+6*W+u]))connected++;
 if(connected>=4)return new int[]{x-1,y};}}
 return new int[]{-1,-1};}
 static double detail(int[] v,int x,int y,int w,int h){
 double s=0;for(int b=y;b<y+h;b++)for(int a=x;a<x+w;a++){
 int j=b*W+a;for(int k:new int[]{1,W})s+=abs((v[j+k]>>8&255)-(v[j-k]>>8&255));}
 return s/(2*w*h);}
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 var panel=new BufferedImage(1188,6*245,1);var g=panel.createGraphics();g.setColor(new Color(0xf2f6fa));g.fillRect(0,0,1188,1470);
 var sample=Arrays.asList(0,15,19,23,72,78);
 int[] rest=get(d.resolve("../v1-turn-r13/hair-art/N0278-plain.png").toFile()).getRGB(0,0,W,H,null,0,W);
 try(var out=new PrintWriter(d.resolve("parting.csv").toFile())){
 out.println("frame,time,art,offset,source,crownX,crownYoffset,similarity,apexX,apexY,earGradient,hairGradient");
 for(int i=0;i<=96;i++){
 var r=rows.get(i+1).split(",");
 String[] ids="0 3 6 9 12 15 17 20 23 26 29 32 35 38 41 44 47 50 53 56 59 62 64 67 70 72 75 78 80 83 86 88 91 94 96".split(" ");
 int[] marks={397,404,395,395,392,389,381,377,369,369,368,366,393,400,397,398,401,410,410,410,410,410,417,431,445,445,440,438,425,402,403,398,399,405,397};
 int pos=Arrays.asList(ids).indexOf(""+(i+Integer.parseInt(r[3])));int k=0;
 for(var f:java.util.List.of(d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile(),new File("ZoomOldHair"+(398+i)+".png"),new File("ZoomHair"+(398+i)+".png"))){
 var im=get(f);int[] v=im.getRGB(0,0,W,H,null,0,W);
 var top=crest(rest,v);if(k==0){top[0]=marks[pos];top[1]=0;top[2]=Double.NaN;}var p=apex(v);boolean left=i<48;
 double ear=detail(v,left?469:260,279,42,55),strand=detail(v,left?466:254,188,57,73);
 out.println(i+","+r[1]+","+r[2]+","+r[3]+","+new String[]{"art","r38","r39"}[k]+","+top[0]+","+top[1]+","+top[2]+","+p[0]+","+p[1]+","+ear+","+strand);
 if(sample.contains(i)){
 int x=396*k,y=sample.indexOf(i)*245;
 g.setColor(new Color(0x16273e));g.setFont(new Font("Meiryo",1,16));
 g.drawString(r[1]+" 秒   "+new String[]{"参照原画 "+r[2],"改訂38","改訂39"}[k],x+16,y+20);
 g.drawImage(im,x+4,y+26,x+392,y+241,204,0,592,215,null);
 g.setColor(new Color(0x17bea9));g.fillRect(x+(int)top[0]-201,y+26,3,12);
 g.setColor(new Color(0xeb7449));g.drawOval(x+p[0]-205,y+p[1]+21,10,10);
 }k++;
 }}}
 g.dispose();ImageIO.write(panel,"png",d.resolve("parting.png").toFile());
 }}
