package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Measure extends Audit{
 static int[] read(File f)throws Exception{return ImageIO.read(f).getRGB(0,0,W,H,null,0,W);}
 static int z(int x,int y){
 if(y<147)return x<390?0:1;
 if(y<403&&abs(x-390)>95)return x<390?2:3;
 if(y>=403&&abs(x-390)>130)return x<390?4:5;
 return 6;}
 static double loss(int a,int b){
 int aa=a>>>24,bb=b>>>24;
 return (hair(a)!=hair(b)?1:0)+abs(aa-bb)/320.+min(aa,bb)/255.*min(1,abs((a>>8&255)-(b>>8&255))/64.);
 }
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));
 try(var out=new PrintWriter(dir.resolve("fit.csv").toFile())){
 out.println("frame,zone,negative,neutral,positive");
 for(int i=1;i<96;i++)if(rows.get(i+1).endsWith(",0")){
 int[] ar=read(dir.resolve("../v1-turn-r13/hair-art/"+rows.get(i+1).split(",")[2]+"-plain.png").toFile());
 int[][] a={read(new File("fit"+2*i+"_-1.png")),read(new File(System.getProperty("prior"),"ZoomHair"+(398+i)+".png")),read(new File("fit"+2*i+"_1.png"))};
 double[][] sum=new double[7][3];
 for(int j=0;j<ar.length;j++){
 int r=z(j%W,j/W);
 for(int k=0;k<3;k++)sum[r][k]+=loss(ar[j],a[k][j]);}
 for(int r=0;r<7;r++)out.println(i+","+r+","+sum[r][0]+","+sum[r][1]+","+sum[r][2]);}
 }}
}
