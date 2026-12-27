package fresh;
import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Panel{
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
 public static void main(String[] args)throws Exception{
  root=new File(args[0]);Locale.setDefault(Locale.ROOT);
  var times=Files.readAllLines(file("../frames.csv").toPath());
  var refs=new ArrayList<ArrayList<Ref>>();refs.add(new ArrayList<>());
  for(int n=1;n<7;n++){
   var dir=file("../../../artwork/"+names[n].replace("explain-v2","explain-v3"));
   var group=new ArrayList<Ref>();refs.add(group);
   for(String line:Files.readAllLines(new File(dir,"views.csv").toPath())){
    String[] r=line.split(",");if(!r[6].equals("0"))continue;
    var ref=new Ref(dir,r);group.add(ref);
    if(n==1&&ref.frame==0)refs.get(0).add(ref);
   }
  }
  int[][] crops={{61,28,155,230,230},{130,0,245,208,177},{235,112,74,285,235},{352,225,357,231,308},{470,159,52,198,169},{535,196,122,122,112}};
  String[] columns={"正面原画","回転のみ","回転 ＋ ワープ","最終表示"};
  for(int k=0;k<2;k++){
   var panel=page(1140,1020);var g=draw(panel);
   for(int i=0;i<3;i++){
    int[] r=crops[k*3+i];int f=r[0],y=i*340;
    var row=times.get(f+1).split(",");int n=Arrays.asList(names).indexOf(row[1]);
    var ref=refs.get(n).stream().filter(q->q.id.equals(row[3])).findFirst().get();
    g.setColor(new Color(26,48,73));g.fillRect(0,y,1140,36);g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,18));
    g.drawString(String.format("%s     %.3f 秒      F%d    /    %s",labels[n],Integer.parseInt(row[2])/30.,f,row[3]),16,y+25);
    for(int j=0;j<4;j++){
     var im=j==0?ref.read():ImageIO.read(new File("stage"+(j-1)+"_"+(f*2)+".png"));
     double s=266./Math.max(r[3],r[4]);int w=(int)(s*r[3]),h=(int)(s*r[4]),cx=j*285+142,x=cx-w/2,top=y+201-h/2;
     g.setColor(new Color(26,48,73));g.drawString(columns[j],cx-g.getFontMetrics().stringWidth(columns[j])/2,y+60);
     g.drawImage(im,x,top,x+w,top+h,r[1],r[2],r[1]+r[3],r[2]+r[4],null);
    }
   }
   g.dispose();ImageIO.write(panel,"png",file("stages"+(k+1)+".png"));
  }
 }
}
