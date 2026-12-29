package fresh;
import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Reference{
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
 static int[] rect(int n){
  return switch(n){
   case 1,2->new int[]{0,168,292,482};
   case 3->new int[]{71,32,370,555};
   case 4->new int[]{32,245,448,550};
   case 5->new int[]{140,36,232,204};
   case 6->new int[]{192,107,128,100};
   default->new int[]{0,0,512,1024};
  };
 }
 static String stats(BufferedImage a,BufferedImage b,int[] r){
  long sum=0,area=0,union=0,both=0;
  for(int y=r[1];y<r[1]+r[3];y++)for(int x=r[0];x<r[0]+r[2];x++){
   int u=a.getRGB(x,y),v=b.getRGB(x,y);
   boolean i=diff(u,bg.getRGB())>60,j=diff(v,bg.getRGB())>60;
   if(i||j)union++;if(i&&j)both++;
   sum+=diff(u,v);area++;
  }
  return String.format(Locale.ROOT,"%.3f,%.5f",sum/(3.*area),both/(double)Math.max(1,union));
 }
 static void title(Graphics2D g,String text,int x,int y,int size){
  g.setFont(new Font("Meiryo",1,size));g.drawString(text,x,y);
 }
 static void pane(Graphics2D g,BufferedImage b,int x,int y,int w,int h,int[] r){
  double k=Math.min(w/(double)r[2],h/(double)r[3]);int a=(int)(k*r[2]),c=(int)(k*r[3]);
  x+=(w-a)/2;y+=(h-c)/2;g.drawImage(b,x,y,x+a,y+c,r[0],r[1],r[0]+r[2],r[1]+r[3],null);
 }
 public static void main(String[] args)throws Exception{
  root=new File(args[0]);Locale.setDefault(Locale.ROOT);
  var times=Files.readAllLines(file("../../rigs/v1/Bone/frames.csv").toPath());

  var refs=new ArrayList<ArrayList<Ref>>();refs.add(new ArrayList<>());
  for(int n=1;n<7;n++){
   var dir=file("../../artwork/"+names[n].replace("explain-v2","explain-v3"));
   var group=new ArrayList<Ref>();refs.add(group);
   for(String line:Files.readAllLines(new File(dir,"views.csv").toPath())){
    String[] r=line.split(",");if(!r[6].equals("0"))continue;
    var ref=new Ref(dir,r);group.add(ref);
    if(n==1&&ref.frame==0)refs.get(0).add(ref);
   }
  }
  var used=Files.readAllLines(file("reference-ids.csv").toPath());
  for(int t=0;t<567;t++){
   var row=used.get(t+1).split(",");int n=Arrays.asList(names).indexOf(row[2]);
   var ref=refs.get(n).stream().filter(r->r.id.equals(row[5])).findFirst().get();
   var path=new File(row[5]+".png");if(!path.exists())ImageIO.write(ref.read(),"png",path);
  }
 }
}
