package fresh;
import java.nio.file.*;import java.io.*;import java.awt.image.*;import java.util.*;import javax.imageio.*;import static java.lang.Math.*;
class Check46 extends Skin45{
 static double l(int c){return .299*(c>>16&255)+.587*(c>>8&255)+.114*(c&255);}
 static double contrast(BufferedImage a,int x,int y){
 double mn=255;for(int t=-3;t<=3;t++)mn=min(mn,l(a.getRGB(x,y+t)));
 return max(0,(l(a.getRGB(x,y-6))+l(a.getRGB(x,y+6)))/2-mn);}
 static File file(int rev,int i){return new File(rev==45?System.getProperty("prior"):".","ZoomHair"+(398+i)+".png");}
 static boolean shadow(int c){return flesh(c)&&!light(c);}
 public static void main(String[]args)throws Exception{
 var dir=Path.of(args[0]);
 try(var out=new PrintWriter(dir.resolve("detail.csv").toFile());var mid=new PrintWriter(dir.resolve("ink.csv").toFile())){
 out.println("frame,browEdge45,browEdge46,neckSamples,neckStep45,neckStep46");
 mid.println("from,samples,integerContrast,half45,half46,absDeviation45,absDeviation46");
 BufferedImage prev=null;
 for(int i=0;i<97;i++){
 var a=ImageIO.read(file(45,i));var b=ImageIO.read(file(46,i));
 double[] count={0,0,0,0};int n=0;
 for(int y=195;y<434;y++)for(int x=235;x<545;x++){
 int j=0;boolean ok=y>=354&&abs(x-392)<135;
 if(ok)for(int t=-1;t<=1;t++)if(!shadow(a.getRGB(x+t,y))||!shadow(a.getRGB(x,y+t)))ok=false;
 if(ok)n++;
 for(var im:new BufferedImage[]{a,b}){
 int c=im.getRGB(x,y);double d=abs(4*l(c)-l(im.getRGB(x-1,y))-l(im.getRGB(x+1,y))-l(im.getRGB(x,y-1))-l(im.getRGB(x,y+1)));
 if(ok)count[j+2]+=d/4;
 if(y>=201&&y<263&&x>=250&&x<530)count[j]+=d/4;j++;}
 }
 out.printf(Locale.ROOT,"%d,%.4f,%.4f,%d,%.4f,%.4f%n",i,count[0]/17360,count[1]/17360,n,count[2]/max(1,n),count[3]/max(1,n));
 var cur=a.getSubimage(210,320,360,142);
 if(i>0){
 var p=ImageIO.read(new File("mid45_"+(i-1)+".png"));var q=ImageIO.read(new File(System.getProperty("prior"),"mid47_"+(i-1)+".png"));
 double[] sums=new double[5];int num=0;
 for(int x=32;x<328;x++){
 int[] at=new int[2];int k=0;
 for(var im:new BufferedImage[]{prev,cur}){
 double peak=0;
 for(int y=79;y<=130;y++){
 if(!light(im.getRGB(x,y-6))||!flesh(im.getRGB(x,y+6)))continue;
 double v=l(im.getRGB(x,y-6))-l(im.getRGB(x,y));
 if(v>peak&&v>65){peak=v;at[k]=y;}}k++;}
 if(at[0]==0||at[1]==0||abs(at[0]-at[1])>4)continue;
 int y=(at[0]+at[1]+1)/2;
 double target=(contrast(prev,x,at[0])+contrast(cur,x,at[1]))/2;
 double v=contrast(p,x,y),u=contrast(q,x,y);
 sums[0]+=target;sums[1]+=v;sums[2]+=u;sums[3]+=abs(v-target);sums[4]+=abs(u-target);num++;
 }
 mid.print((i-1)+","+num);for(double s:sums)mid.print(","+(num==0?"":String.format(Locale.ROOT,"%.3f",s/num)));mid.println();
 }prev=cur;
 }}}}
