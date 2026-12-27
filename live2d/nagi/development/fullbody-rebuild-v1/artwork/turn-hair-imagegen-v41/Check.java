import java.io.*;
import java.util.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
class Check extends Audit{
 public static void main(String[] args)throws Exception{
 Locale.setDefault(Locale.US);
 try(var out=new PrintWriter("actual.csv")){
 out.println("time,hairDiffPct,extraSkin,coveredSkin,changePct,meanAbsRGB,referenceGapCovered,stackMismatch");
 Pic prev=null;
 for(int i=0;i<33;i++){
 String f=String.format("f%03d.png",3*i);
 Pic a=new Pic("full/"+f,1),c=new Pic("composite/"+f,1);
 int lost=0,cover=0,gap=0;
 long sum=0;
 for(int j=0;j<N;j++){
 if(j/W<275){if(a.m[j]&&skin(c.a[j]))lost++;if(c.m[j]&&skin(a.a[j]))cover++;}
 if(j/W<275&&g(a.a[j])>=229&&b(a.a[j])>=232&&c.m[j])gap++;
 sum+=Math.abs(g(c.a[j])-g(a.a[j]))+Math.abs(r(c.a[j])-r(a.a[j]))+Math.abs(b(c.a[j])-b(a.a[j]));
 }
 BufferedImage raw=ImageIO.read(new File("bare/"+f));
 for(String k:new String[]{"back","long","short","bangs"}){
 var layer=ImageIO.read(new File("layers/"+k+"/"+f));var gg=raw.createGraphics();gg.drawImage(layer,0,0,null);gg.dispose();}
 var saved=ImageIO.read(new File("composite/"+f));int mismatch=0;
 for(int y=0;y<raw.getHeight();y++)for(int x=0;x<raw.getWidth();x++)if(raw.getRGB(x,y)!=saved.getRGB(x,y))mismatch++;
 out.printf("%.2f,%.2f,%d,%d,%s,%.2f,%d,%d%n",i*.1,diff(a.m,c.m,0,H),lost,cover,prev==null?"":String.format("%.2f",diff(prev.m,c.m,0,H)),sum/(3.*N),gap,mismatch);
 prev=c;
 }}}
}
