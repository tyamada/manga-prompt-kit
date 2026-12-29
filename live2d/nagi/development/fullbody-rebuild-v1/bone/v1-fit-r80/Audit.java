package fresh;
import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Audit{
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
 static String[] parts={"shoulder.R","upper.R","forearm.R","cuff.R","hand.R","shoulder.L","upper.L","forearm.L","cuff.L","hand.L"};
 static String[] joints={"shoulder","elbow","wrist","middleTip"};
 static double[][][] anchors=new double[85][8][2];
 static double[] anchor(int i,int j){
  double[] a=anchors[i/2][j],b=anchors[(i+1)/2][j];return new double[]{(a[0]+b[0])/2,(a[1]+b[1])/2};
 }
 static BufferedImage flat(BufferedImage a){var b=page(W,H);var g=draw(b);g.drawImage(a,0,0,null);g.dispose();return b;}
 static class Mask{
  BitSet shape=new BitSet(W*H),edge=new BitSet(W*H);
  double cx,cy,angle,width,length;
  Mask(BufferedImage im,int i,int k){
   int s=k/5*4,n=k%5;
   int j=s+new int[]{0,0,1,2,2}[n];
   double[] a=anchor(i,j),b=anchor(i,j+(n==3?0:1));
   double dx=b[0]-a[0],dy=b[1]-a[1],len=Math.max(1,Math.hypot(dx,dy));
   double sx=0,sy=0,xx=0,yy=0,xy=0;
   for(int y=(int)Math.min(a[1],b[1])-44;y<=Math.max(a[1],b[1])+44;y++)
   for(int x=Math.max(0,(int)Math.min(a[0],b[0])-48);x<=Math.min(W-1,Math.max(a[0],b[0])+48);x++){
    double u=x-a[0],v=y-a[1],along=(dx*u+dy*v)/len,across=Math.abs(dx*v-dy*u)/len;
    if(!(switch(n){
     case 0->Math.abs(u)<31&&v>=-36&&v<20;
     case 1->along>8&&along<len&&across<30;
     case 2->along>=-15&&along<=len+5&&across<36;
     case 3->Math.hypot(u,v)<24;
     default->along>=-9&&along<len+23&&across<46;
    }))continue;
    int p=im.getRGB(x,y),r=p>>16&255,g=p>>8&255,h=p&255;
    if(n==4?r>165&&r>g+12&&r>h+15:g>136&&g<240&&h>=g+5&&h>=r+2&&r>g-4){
     shape.set(y*W+x);sx+=x;sy+=y;xx+=x*x;xy+=x*y;yy+=y*y;
    }
   }
   double count=Math.max(1,shape.cardinality());cx=sx/count;cy=sy/count;
   xx=xx/count-cx*cx;yy=yy/count-cy*cy;xy=xy/count-cx*cy;
   angle=Math.toDegrees(.5*Math.atan2(2*xy,xx-yy));
   double d=Math.hypot(2*xy,xx-yy);
   width=Math.sqrt(Math.max(0,6*(xx+yy-d)));length=Math.sqrt(6*(xx+yy+d));
   for(int p=shape.nextSetBit(0);p>=0;p=shape.nextSetBit(p+1))
    if(!shape.get(p-1)||!shape.get(p+1)||!shape.get(p-W)||!shape.get(p+W))edge.set(p);
  }
  double boundary(Mask b){
   int miss=0;
   for(int p=edge.nextSetBit(0);p>=0;p=edge.nextSetBit(p+1)){
    boolean ok=false;
    for(int v=-2;v<=2&&!ok;v++){int q=b.edge.nextSetBit(p+v*W-2);ok=q>=0&&q<=p+v*W+2;}
    if(!ok)miss++;
   }
   return miss;
  }
  String metrics(Mask b,Mask prev){
   var union=(BitSet)shape.clone();union.or(b.shape);
   var both=(BitSet)shape.clone();both.and(b.shape);
   double da=Math.abs(angle-b.angle);
   return String.format(Locale.ROOT,"%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.4f,%.4f,%.3f,%.3f,%.3f",
   shape.cardinality(),cx,cy,angle,width,length,both.cardinality()/(double)Math.max(1,union.cardinality()),
   (boundary(b)+b.boundary(this))/Math.max(1,edge.cardinality()+b.edge.cardinality()),
   Math.hypot(cx-b.cx,cy-b.cy),Math.min(da,180-da),prev==null?0:Math.hypot(cx-prev.cx,cy-prev.cy));
  }
 }
 static void render(String[] args)throws Exception{
  root=new File(args[0]);var old=Path.of(args[1]);var prev=new Mask[3][10];
  var dir=file("../../artwork/explain-v3");var refs=new TreeMap<Integer,Ref>();
  for(var line:Files.readAllLines(new File(dir,"views.csv").toPath())){
   var row=line.split(",");if(!row[6].equals("0"))continue;var r=new Ref(dir,row);refs.putIfAbsent(2*r.frame,r);
  }
  for(var line:Files.readAllLines(file("../v1-fit-r78/anchors-r1.csv").toPath())){
   var r=line.split(",");if(!r[1].equals("explain-v2"))continue;
   int j=Arrays.asList(joints).indexOf(r[4].split("[.]")[0]);if(j<0)continue;
   anchors[Integer.parseInt(r[2])][j+(r[4].endsWith("L")?4:0)]=new double[]{256+Double.parseDouble(r[9]),45.5+Double.parseDouble(r[10])};
  }
  System.out.println(refs.keySet());
  try(var log=new PrintWriter(file("regions.csv"),"UTF-8")){
   log.println("sample,seconds,reference,offset60,part,version,pixels,x,y,axisDeg,effectiveWidth,effectiveLength,iou,edgeMiss2,positionError,axisError,step");
   Ref cached=null;BufferedImage art=null;
   for(int i=0;i<=168;i++){
    int l=refs.floorKey(i),h=refs.ceilingKey(i),at=i-l<=h-i?l:h;
    var ref=refs.get(at);if(cached!=ref){art=ref.read();cached=ref;}
    var imgs=new BufferedImage[]{art,flat(ImageIO.read(old.resolve("before"+i+".png").toFile())),flat(ImageIO.read(new File("after"+i+".png")))};
    for(int k=0;k<10;k++){
     Mask target=null;
     for(int z=0;z<3;z++){
      var m=new Mask(imgs[z],i,k);if(z==0)target=m;
      log.printf(Locale.ROOT,"%d,%.5f,%s,%d,%s,%s,%s%n",i,i/60.,ref.id,at-i,parts[k],new String[]{"art","r79","r80"}[z],m.metrics(target,prev[z][k]));
      prev[z][k]=m;
     }
    }
    var b=page(1440,800);var g=draw(b);g.setColor(new Color(21,38,61));g.fillRect(0,0,1440,68);
    for(int z=0;z<3;z++){
     int x=z*480;g.setFont(new Font("Meiryo",1,22));g.setColor(z==2?new Color(125,240,209):Color.WHITE);
     g.drawString(new String[]{"原画 "+ref.id+"   "+String.format(Locale.ROOT,"%.3f 秒",at/60.),"改訂79","改訂80"}[z],x+18,42);
     g.drawImage(imgs[z],x,68,x+480,608,42,186,426,618,null);
     var w=anchor(i,2);int ax=Math.max(0,(int)w[0]-118),ay=(int)w[1]-36;
     g.drawImage(imgs[z],x,610,x+480,800,ax,ay,ax+192,ay+76,null);
     g.setColor(new Color(160,170,190));g.drawLine(x,68,x,800);g.drawLine(x,609,x+480,609);
    }
    g.setColor(Color.WHITE);g.drawString(String.format(Locale.ROOT,"%s  %.3f 秒",i%2==0?"コマ":"中間",i/60.),1190,42);g.dispose();
    ImageIO.write(b,"png",new File("board"+i+".png"));
    if(i==72||i==50)ImageIO.write(b,"png",file("time"+i+".png"));
   }
  }
 }
 public static void main(String[] args)throws Exception{render(args);}
}
