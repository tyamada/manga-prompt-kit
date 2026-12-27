package fresh;
import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Residual{
 static File root;
 static File file(String p){return new File(root,p);}
 static String[] names={"idle","wave-v5","explain-v2","bow-v6","shift-v5","turn-v3","mouth-v6"};
 static String[] labels={"待機","あいさつ","説明","お礼","左右の重心移動","顔の左右往復","口の開閉"};
 static final int W=512,H=1024;
 static final Color bg=new Color(244,246,250);
 static BufferedImage page(int w,int h){
  var b=new BufferedImage(w,h,1);var g=b.createGraphics();g.setColor(bg);g.fillRect(0,0,w,h);g.dispose();return b;
 }
 static Graphics2D draw(BufferedImage b){
  var g=b.createGraphics();g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);return g;
 }
 static class Ref{
  File path;String id,hash;int frame;double cx,top,s;
  Ref(File folder,String[] r){
   path=new File(folder,r[7]);id=r[0];frame=Integer.parseInt(r[1]);hash=r[8];cx=Double.parseDouble(r[9]);top=Double.parseDouble(r[10]);s=Double.parseDouble(r[11]);
  }
  BufferedImage read()throws Exception{
   if(!hash.equals(HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(path.toPath())))))throw new IOException(id);
   var in=ImageIO.read(path);var b=page(W,H);var g=draw(b);
   double k=3718./3720;
   g.translate(256,975-930*k);g.scale(k/s,k/s);g.translate(-cx,-top);g.drawImage(in,0,0,null);g.dispose();return b;
  }
 }
 static int diff(int a,int b){return Math.abs((a&255)-(b&255))+Math.abs((a>>8&255)-(b>>8&255))+Math.abs((a>>16&255)-(b>>16&255));}
 public static void main(String[] args)throws Exception{
 root=new File(args[0]);Locale.setDefault(Locale.ROOT);
 var dir=file("../../artwork/turn-v3");
 var refs=new HashMap<String,Ref>();
 for(String line:Files.readAllLines(new File(dir,"views.csv").toPath())){
  String[] r=line.split(",");if(r[6].equals("0"))refs.put(r[0],new Ref(dir,r));
 }
 var frames=Files.readAllLines(file("../../bone/v1-fit/comparison.csv").toPath());
 var cache=new HashMap<String,BufferedImage>();int i=0;
 try(var out=new PrintWriter(file("residual.csv"))){
 out.println("frame,fringeX,fringeY,leftX,leftY,jawX,jawY");
 for(int t=398;t<=494;t++){
  var ref=refs.get(frames.get(t+1).split(",")[5]);
  if(!cache.containsKey(ref.id))cache.put(ref.id,ref.read());var a=cache.get(ref.id);var b=ImageIO.read(new File("before"+t+".png"));
  int ex=0,left=0;for(var line:Files.readAllLines(file("../v1-fit/anchors.csv").toPath())){
   if(line.startsWith(t+",turn-v3")&&line.contains(",eye.R,"))left=Math.round(Float.parseFloat(line.split(",")[9]));
   if(line.startsWith(t+",turn-v3")&&line.contains(",eye."))ex+=Math.round(Double.parseDouble(line.split(",")[9])*.5);
  }
  out.print(t);
  for(int[] box:new int[][]{{ex-33,31,66,53},{left-14,74,28,13},{ex-44,112,88,31}}){
   double best=1e9;int bx=0,by=0;
   for(int dx=-6;dx<=6;dx++)for(int dy=-5;dy<=5;dy++){
    long sum=0;
    for(int u=256+box[0];u<256+box[0]+box[2];u++)for(int v=45+box[1];v<45+box[1]+box[3];v++)sum+=diff(a.getRGB(u,v),b.getRGB(u-dx,v-dy));
    double score=sum/(3.*box[2]*box[3])+.15*(dx*dx+dy*dy);
    if(score<best){best=score;bx=dx;by=dy;}
   }
   out.print(","+bx+","+by);
  }
  out.println();
 }
 }
 }
}
