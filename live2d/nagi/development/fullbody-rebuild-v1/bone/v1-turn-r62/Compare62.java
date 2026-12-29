import java.io.*;
import java.util.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
class Compare62{
 static final int W=780,H=933;
 static int[] read(File file,int y)throws Exception{return ImageIO.read(file).getRGB(0,y,W,H,null,0,W);}
 static boolean hair(int p){return (p>>>24)>120&&(p>>16&255)<132&&(p&255)>(p>>16&255)+9&&(p>>8&255)<135;}
 static boolean skin(int p){return (p>>>24)>120&&(p>>16&255)>146&&(p>>16&255)>(p&255)+8;}
 static boolean edge(boolean[] p,int j){return p[j]&&(!p[j-1]||!p[j+1]||!p[j-W]||!p[j+W]);}
 static boolean near(boolean[] p,int j){
 for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++)if(x*x+y*y<=4&&edge(p,j+y*W+x))return true;return false;
 }
 public static void main(String[]args)throws Exception{
 var root=Path.of(args[0]);File old=new File(System.getProperty("prior"));
 String[] names={"bangs","short","long","back","full"};
 var rows=Files.readAllLines(root.resolve("overall.csv"));
 try(var out=new PrintWriter(root.resolve("audit/art.csv").toFile())){
 out.println("k,group,ref,offsetSec,refArea,area61,area62,xor61,xor62,edgeMiss61,edgeMiss62,skinCovered61,skinCovered62,hairToSkin61,hairToSkin62");
 for(int j=0;j<5;j++){
 int[] art=null;String last="";
 for(int k=0;k<=192;k++){
 boolean full=j==4;int tick=6*((k+2)/6);
 var row=rows.get(k+1).split(",");
 String ref=full?row[1]:String.format("f%03d",tick/2);
 if(!ref.equals(last))art=read(root.resolve(full?"../v1-turn-r13/hair-art/"+ref+"-plain.png":"../../artwork/turn-hair-imagegen-v61/layers/"+names[j]+"/"+ref+".png").toFile(),0);last=ref;
 String s=j==0?"bang":names[j];
 String filename=full?(k%2==0?"ZoomHair"+(398+k/2):"mid62_"+(k/2)):s+(j==3?"":"62")+k;
 String prev=full?filename.replace("mid62_","mid61_"):s+(j==3?"":"61")+k;
 int[] a=read(new File(old,prev+".png"),full?0:47),b=read(new File(filename+".png"),full?0:47);
 int[] count=new int[11];
 boolean[] p=new boolean[W*H],q=p.clone(),r=p.clone();
 for(int i=0;i<p.length;i++){
 p[i]=full?hair(art[i]):(art[i]>>>24)>=128;q[i]=full?hair(a[i]):(a[i]>>>24)>=128;r[i]=full?hair(b[i]):(b[i]>>>24)>=128;
 }
 for(int y=4;y<H-4;y++)for(int x=4;x<W-4;x++){
 int i=y*W+x;if(p[i])count[0]++;
 if(q[i])count[1]++;if(r[i])count[2]++;
 if(q[i]!=p[i])count[3]++;if(r[i]!=p[i])count[4]++;
 if(edge(p,i)){if(!near(q,i))count[5]++;if(!near(r,i))count[6]++;}
 if(full&&y<392&&x>=150&&x<630){
 if(skin(art[i])){if(q[i])count[7]++;if(r[i])count[8]++;}
 if(p[i]){if(skin(a[i]))count[9]++;if(skin(b[i]))count[10]++;}
 }}
 out.printf(Locale.ROOT,"%d,%s,%s,%.5f",k,names[j],ref,full?Double.parseDouble(row[2])/30.:(tick-k)/60.);
 for(int v:count)out.print(","+v);out.println();
 }out.flush();System.out.println(names[j]);
 }}}
}
