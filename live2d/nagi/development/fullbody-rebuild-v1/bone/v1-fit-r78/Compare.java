package fresh;
import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Compare{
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
 static BufferedImage flat(BufferedImage raw){var im=page(W,H);var g=im.createGraphics();g.drawImage(raw,0,0,null);g.dispose();return im;}
 static int[] focus(int n){
  return switch(n){
   case 1->new int[]{0,203,208,265};
   case 2->new int[]{48,247,160,213};
   case 3->new int[]{152,65,210,235};
   case 4->new int[]{55,343,400,275};
   case 6->new int[]{215,124,83,70};
   default->rect(n);
  };
 }
 static int changes(BufferedImage a,BufferedImage b){
  int[] x=a.getRGB(0,0,W,H,null,0,W),y=b.getRGB(0,0,W,H,null,0,W);int c=0;
  for(int i=0;i<x.length;i++)if(x[i]!=y[i])c++;
  return c;
 }
 public static void main(String[]args)throws Exception{
  Locale.setDefault(Locale.ROOT);root=new File(args[0]);
  Path prev=Path.of(args[1]);
  var ids=Files.readAllLines(file("reference-ids.csv").toPath());
  var enc=new ProcessBuilder("ffmpeg","-loglevel","error","-f","rawvideo","-y","-pix_fmt","bgr24","-s","1536x1104","-r","30","-i","pipe:0","-pix_fmt","yuv420p","-c:v","libx264","-crf","15","-movflags","+faststart",file("comparison.mp4").getAbsolutePath()).redirectError(ProcessBuilder.Redirect.INHERIT).start();
  var board=new BufferedImage(1536,1104,BufferedImage.TYPE_3BYTE_BGR);
  BufferedImage prevOld=null,prevNew=null;
  try(var out=enc.getOutputStream();var log=new PrintWriter(file("comparison.csv"),"UTF-8")){
   log.println("total,motion,frame,seconds,art,offsetFrames,match,changedRGBA,mae77,iou77,mae78,iou78,focus77,focusIoU77,focus78,focusIoU78,step77,stepIoU77,step78,stepIoU78");
   for(int t=0;t<567;t++){
    String[] r=ids.get(t+1).split(",");int n=Arrays.asList(names).indexOf(r[2]);
    var a=ImageIO.read(prev.resolve(r[5]+".png").toFile());
    var b=ImageIO.read(prev.resolve("before"+t+".png").toFile());
    var c=ImageIO.read(new File("after"+t+".png"));
    int pixels=changes(b,c);if((n==0||n==5)&&pixels!=0)throw new IOException("protected "+t+" "+pixels);
    b=flat(b);c=flat(c);if(t==0){prevOld=b;prevNew=c;}
    var z=rect(n);var box=focus(n);
    log.println(String.join(",",r[0],r[2],r[3],r[4],r[5],r[6],r[7],""+pixels,stats(a,b,z),stats(a,c,z),stats(a,b,box),stats(a,c,box),stats(prevOld,b,rect(0)),stats(prevNew,c,rect(0))));
    prevOld=b;prevNew=c;
    var g=draw(board);g.setColor(bg);g.fillRect(0,0,1536,1104);
    g.setColor(new Color(21,38,61));g.fillRect(0,0,1536,80);
    var full=n>=5?new int[]{114,36,284,248}:rect(0);
    for(int i=0;i<3;i++){
     g.setColor(i==2?new Color(110,230,206):Color.WHITE);
     title(g,new String[]{"正面原画   "+r[5],"改訂77","改訂78"}[i],512*i+22,33,24);
     title(g,i==0?(n==0?"待機原画":r[6].equals("0")?"同時刻":"最寄りの原画  "+r[6]+" コマ"):labels[n]+"    "+r[4]+" 秒    F"+t,512*i+22,63,19);
     var im=i==0?a:i==1?b:c;
     if(n>=5){pane(g,im,i*512,88,512,480,full);pane(g,im,i*512,580,512,504,box);}
     else pane(g,im,i*512,80,512,1024,full);
     g.setColor(new Color(190,202,215));g.drawLine(i*512,80,i*512,1104);
    }
    g.dispose();out.write(((java.awt.image.DataBufferByte)board.getRaster().getDataBuffer()).getData());
    if(Set.of(54,130,235,315,535).contains(t))ImageIO.write(board,"png",file("F"+t+".png"));
    if(t%50==0){log.flush();System.out.println("PASS "+t);}
   }
  }
  if(enc.waitFor()!=0)throw new IOException("ffmpeg");
 }
}
