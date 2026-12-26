package fresh;
import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Review{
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
  var last=ImageIO.read(new File("audit566.png"));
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
  var cache=new HashMap<Ref,BufferedImage>();
  var table=Files.readAllLines(file("../../bone/v1-auto/comparison.csv").toPath());
  var anchors=Files.readAllLines(file("anchors.csv").toPath());
  int[] select={54,61,130,235,242,352,462,470,517,535};
  int[][] crops={{0,234,238,180},{36,123,229,292},{45,288,160,127},{121,75,270,210},{120,377,280,223},{249,351,230,354},{158,52,197,169},{159,52,198,169},{196,122,122,91},{196,122,122,91}};
  String[] js={"elbow.R wrist.R","elbow.R wrist.R","thumbTip.R middleTip.R wrist.R","nose chin","wrist.R wrist.L middleTip.R middleTip.L","wrist.L knee.L","nose mouth ear.R","nose ear.R eye.L","eye.R eye.L mouth","eye.R eye.L mouth"};
  try(var log=new PrintWriter(file("silhouette.csv"),"UTF-8")){
  log.println("total,art,offset,armRowLeftArt,armRowLeftVideo,armRowRightArt,armRowRightVideo,kneeRowLeftArt,kneeRowLeftVideo,kneeRowRightArt,kneeRowRightVideo");
  for(int t=0;t<567;t++){
   var r=table.get(t+1).split(",");int n=Arrays.asList(names).indexOf(r[2]),f=Integer.parseInt(r[3]);
   if(f==0)cache.clear();
   var ref=refs.get(n).stream().filter(v->v.id.equals(r[5])&&v.frame==f+Integer.parseInt(r[6])).findFirst().get();
   if(!cache.containsKey(ref))cache.put(ref,ref.read());
   var a=cache.get(ref);var b=ImageIO.read(new File("audit"+t+".png"));
   if(!stats(a,b,rect(n)).equals(r[8]+","+r[9])||!stats(last,b,rect(0)).equals(r[10]+","+r[11]))throw new IOException("mismatch "+t);
   last=b;
   if(n<5){
    log.print(t+","+ref.id+","+r[6]);
    for(int y:new int[]{507,673})for(int sign:new int[]{1,-1})for(var im:new BufferedImage[]{a,b}){
     int[] z=new int[11];
     for(int j=-5;j<=5;j++){
      z[j+5]=-1;
      for(int x=sign>0?0:511;x>=0&&x<512;x+=sign){
       if(diff(im.getRGB(x,y+j),bg.getRGB())>100){z[j+5]=x;break;}
      }
     }
     Arrays.sort(z);log.print(","+(z[5]<0?"":z[5]-256+""));
    }
    log.println();
   }
   for(int i=0;i<select.length;i++)if(t==select[i]){
    var page=page(1280,438);var g=draw(page);
    g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
    var dark=new Color(21,45,68);g.setColor(dark);g.fillRect(0,0,1280,58);g.setColor(Color.WHITE);
    title(g,labels[n]+String.format("   %.3f 秒    %s",f/30.,ref.id),22,38,22);
    title(g,"原画の読取点",524,37,18);title(g,"ボーン",782,37,18);title(g,"パーツの測定点",990,37,18);
    Color[] colors={new Color(176,45,118),new Color(0,131,160),new Color(225,91,16)};
    for(int l=0;l<3;l++)symbol(g,l,new int[]{500,758,966}[l],30,colors[l]);
    int[] box=crops[i];
    int w=416,h=323;double k=Math.min(w/(double)box[2],h/(double)box[3]);int ww=(int)(k*box[2]),hh=(int)(k*box[3]);
    for(int l=0;l<3;l++){
     int base=6+426*l;g.setColor(dark);title(g,new String[]{"正面原画","Live2D","Live2D と測定点"}[l],base+128,90,19);
     pane(g,l==0?a:b,base,100,w,h,box);
     if(l==1)continue;
     for(String s:anchors.subList(1,anchors.size())){
      var x=s.split(",",-1);if(!x[0].equals(""+t)||!Arrays.asList(js[i].split(" ")).contains(x[4]))continue;
      int[] order=l==0?new int[]{0}:new int[]{1,2};
      for(int j:order){
       int z=new int[]{11,7,9}[j];if(x[z].isEmpty())continue;
       int u=base+(w-ww)/2+(int)Math.round((256+Double.parseDouble(x[z])*3718/3720-box[0])*ww/box[2]);
       int v=100+(h-hh)/2+(int)Math.round((975+(Double.parseDouble(x[z+1])-930)*3718/3720-box[1])*hh/box[3]);
       if(u>base&&u<base+w&&v>100&&v<425)symbol(g,j,u,v,colors[j]);
      }
     }
    }
    g.dispose();ImageIO.write(page,"png",file("F"+t+".png"));
   }
  }
  }
  System.out.println("PASS 567");
 }
 static void symbol(Graphics2D g,int j,int x,int y,Color c){
  for(int a=0;a<2;a++){
   g.setColor(a==0?Color.WHITE:c);g.setStroke(new BasicStroke(a==0?5:3));
   if(j==0)g.drawRect(x-5,y-5,10,10);
   else if(j==1)g.drawOval(x-7,y-7,14,14);
   else {g.drawLine(x-5,y,x+5,y);g.drawLine(x,y-5,x,y+5);}
  }
 }
}
