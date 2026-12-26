package fresh;
import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Turn{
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
 var sheet=page(1140,930);
 for(int t=398;t<=494;t++){
  String[] row=frames.get(t+1).split(",");
  String id=row[5];Ref ref=refs.get(id);
  if(!cache.containsKey(id))cache.put(id,ref.read());
  var a=cache.get(id);var b=ImageIO.read(new File("v"+t+".png"));
  if(!row[6].equals("0"))continue;
  var g=draw(sheet);int x=i%2*570,y=i%6/2*310;
  g.setColor(new Color(24,50,72));g.fillRect(x,y,567,34);g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,15));g.drawString(String.format("%s 秒    F%d     %s    原画                            Live2D",row[4],t,id),x+12,y+23);
  for(var img:new BufferedImage[]{a,b}){
   g.drawImage(img,x+7,y+35,x+277,y+305,126,35,386,295,null);x+=283;
  }g.dispose();i++;
  if(i%6==0||t==494){ImageIO.write(sheet,"png",file("sheet"+((i+5)/6)+".png"));sheet=page(1140,930);}
 }
 }
}
