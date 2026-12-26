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
 public static void main(String[] args)throws Exception{
  root=new File(args[0]);Locale.setDefault(Locale.ROOT);
  var times=Files.readAllLines(file("../../rigs/v1/Bone/frames.csv").toPath());
  var last=ImageIO.read(new File("decoded566.png"));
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
  var encoder=new ProcessBuilder("ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1600x1080","-r","30","-i","pipe:0","-pix_fmt","yuv420p","-crf","15","-c:v","libx264","-movflags","+faststart",file("comparison.mp4").getAbsolutePath()).redirectError(ProcessBuilder.Redirect.INHERIT).start();
  var out=encoder.getOutputStream();
  var rgb=new BufferedImage(1600,1080,BufferedImage.TYPE_3BYTE_BGR);
  var cache=new HashMap<Ref,BufferedImage>();
  try(var log=new PrintWriter(file("comparison.csv"),"UTF-8");var alt=new PrintWriter(file("references.csv"),"UTF-8")){
   log.println("total,seconds,motion,frame,localSeconds,id,offsetFrames,match,regionMAE,regionIoU,stepMAE,stepIoU");
   alt.println("motion,frame,id,regionMAE,regionIoU,sha256");
   for(int t=0;t<567;t++){
    var line=times.get(t+1).split(",");int f=Integer.parseInt(line[2]),n=Arrays.asList(names).indexOf(line[1]);
    if(f==0)cache.clear();
    var group=refs.get(n);var ref=group.stream().min(Comparator.comparingInt(a->Math.abs(a.frame-f))).get();
    var b=ImageIO.read(new File("decoded"+t+".png"));
    int[] r=rect(n);
    for(var q:group)if(q.frame==f||q==ref){
     if(!cache.containsKey(q))cache.put(q,q.read());
     if(n!=0&&q.frame==f)alt.println(names[n]+","+f+","+q.id+","+stats(cache.get(q),b,r)+","+q.hash);
    }
    var a=cache.get(ref);
    String match=n==0?"idle":ref.frame==f?"exact":"nearest";
    log.printf("%d,%.3f,%s,%d,%.3f,%s,%d,%s,%s,%s%n",t,t/30.,names[n],f,f/30.,ref.id,ref.frame-f,match,stats(a,b,r),stats(last,b,rect(0)));
    last=b;
    int[] crop=switch(t){
     case 54->new int[]{16,228,215,171};
     case 61->new int[]{38,126,222,269};
     case 130->new int[]{42,263,188,147};
     case 235,242->new int[]{118,81,278,256};
     case 315,352->new int[]{94,338,324,307};
     case 462,470->new int[]{149,32,211,196};
     case 517,535->new int[]{189,97,133,117};
     default->null;
    };
    if(crop!=null){
     var plate=page(1020,416);var pen=draw(plate);
     pen.setColor(new Color(22,44,69));pen.fillRect(0,0,1020,45);
     pen.setColor(Color.WHITE);title(pen,labels[n]+String.format("     %.3f 秒    F%d     %s",f/30.,t,ref.id),18,31,22);
     pen.setColor(new Color(22,44,69));title(pen,"原画",145,76,21);title(pen,"修正前",475,76,21);title(pen,"修正後",815,76,21);
     pane(pen,a,5,86,330,325,crop);pane(pen,ImageIO.read(new File("before"+t+".png")),345,86,330,325,crop);pane(pen,b,685,86,330,325,crop);
     pen.dispose();ImageIO.write(plate,"png",file("F"+t+".png"));
    }
    var board=page(1600,1080);var g=draw(board);
    g.setColor(new Color(26,46,64));g.fillRect(0,0,1600,84);
    g.setColor(Color.WHITE);title(g,labels[n],32,55,32);
    title(g,String.format("通し  %06.3f 秒    F%03d",t/30.,t),385,53,23);
    title(g,String.format("動作内  %05.3f 秒",f/30.),735,53,23);
    title(g,ref.id+"   "+(n==0?"待機原画":f==ref.frame?"同時刻の原画":String.format("近接原画  %+d コマ",ref.frame-f)),1150,53,23);
    g.setColor(new Color(215,225,232));g.fillRect(514,98,2,958);g.fillRect(1038,98,2,958);
    g.setColor(new Color(25,60,78));title(g,"正面原画",177,137,24);title(g,"3Dボーン版 v1 改訂1",680,137,24);
    int[] full=n==5||n==6?new int[]{105,10,302,315}:rect(0);
    pane(g,a,4,150,505,910,full);pane(g,b,525,150,505,910,full);
    title(g,"原画",1280,132,22);pane(g,a,1050,148,540,410,r);
    title(g,"モデル",1270,603,22);pane(g,b,1050,620,540,410,r);
    g.dispose();var gfx=rgb.createGraphics();gfx.drawImage(board,0,0,null);gfx.dispose();out.write(((java.awt.image.DataBufferByte)rgb.getRaster().getDataBuffer()).getData());
    if(t%100==0)System.out.println("PASS "+t);
   }
  }
  out.close();if(encoder.waitFor()!=0)throw new IOException("video");System.out.println("PASS end");
 }
}
