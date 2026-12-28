package fresh;
import java.io.*;import java.nio.file.*;import javax.imageio.*;import java.awt.image.*;import static java.lang.Math.*;
class Compare44 extends Audit{
 static int[] read(File file)throws Exception{return ImageIO.read(file).getRGB(0,0,W,H,null,0,W);}
 static boolean flesh(int c){int r=c>>16&255;return r>155&&r>(c>>8&255)+17&&r>(c&255)+19;}
 static int[] flat(File f)throws Exception{var out=new BufferedImage(W,H,1);var g=out.createGraphics();g.setColor(new java.awt.Color(0xf2f6fa));g.fillRect(0,0,W,H);g.drawImage(ImageIO.read(f),0,0,null);g.dispose();return out.getRGB(0,0,W,H,null,0,W);}
 static boolean dark(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return (c>>>24)>=128&&r<175&&g<165&&b>g+8&&b>r+4&&r>=g-12;}
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var root=dir.resolve("../../artwork/turn-hair-imagegen-v61");
 try(var csv=new PrintWriter(dir.resolve("layers.csv").toFile());var log=new PrintWriter(dir.resolve("flow.csv").toFile())){
 csv.println("time,part,side,area,missing44,missing45,skin44,skin45");
 log.println("frame,time,top44,top45,changed,upper44,upper45,lower44,lower45,clearHoles");
 int[][] prev=null;
 for(int i=0;i<=96;i++){
 String f="ZoomHair"+(i+398)+".png";
 int[][] b={read(new File(System.getProperty("prior"),f)),read(new File(f))};
 int[] a={H,H,0,0,0,0,0,0};
 for(int j=0;j<W*H;j++){
 for(int k=0;k<2;k++){
 if(b[k][j]>>>24>=128)a[k]=min(a[k],j/W);
 if(prev!=null&&dark(b[k][j])!=dark(prev[k][j]))a[(j<W*445?3:5)+k]++;
 }
 if(b[0][j]!=b[1][j]){a[2]++;if(j>=10*W&&j<(H-10)*W&&enclosed(b[1],j)&&!enclosed(b[0],j))a[7]++;}}
 log.print(i+","+i/30.);for(int v:a)log.print(","+v);log.println();prev=b.clone();
 if(i%3!=0)continue;
 String name=String.format("/f%03d.png",i);
 b[0]=flat(new File(System.getProperty("prior"),f));b[1]=flat(new File(f));int[] mask=new int[W*H];
 for(int k=3;k>=0;k--){
 int[] raw=read(root.resolve("layers/"+parts[k]+name).toFile());
 for(int j=0;j<raw.length;j++)if(raw[j]>>>24>127)mask[j]=dark(raw[j])?k+1:0;}
 int[][] s=new int[8][5];
 for(int j=0;j<mask.length;j++)if(mask[j]>0){
 var q=s[(mask[j]-1)*2+(j%W<390?0:1)];q[0]++;
 for(int k=0;k<2;k++)if(!dark(b[k][j])){q[1+k]++;if(flesh(b[k][j]))q[3+k]++;}}
 for(int k=0;k<8;k++){csv.print(i/30.+","+parts[k/2]+","+(k%2==0?"L":"R"));for(int v:s[k])csv.print(","+v);csv.println();}
 }}}
}
