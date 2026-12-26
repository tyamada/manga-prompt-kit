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
 public static void main(String[] args)throws Exception{
 root=new File(args[0]);Locale.setDefault(Locale.ROOT);
 var dir=file("../../artwork/turn-v3");
 var refs=new HashMap<String,Ref>();
 for(String line:Files.readAllLines(new File(dir,"views.csv").toPath())){
  String[] r=line.split(",");if(r[6].equals("0"))refs.put(r[0],new Ref(dir,r));
 }
 var frames=Files.readAllLines(file("../../bone/v1-fit/comparison.csv").toPath());
 var cache=new HashMap<String,BufferedImage>();int i=0;
 var iris=new HashMap<String,double[]>();
 for(String r:Files.readAllLines(Path.of("pixeltracks.csv"))){
  var p=r.split(",");if(p[1].startsWith("Iris_"))iris.put(p[0]+p[1].substring(5),new double[]{Double.parseDouble(p[3]),Double.parseDouble(p[4])});
 }
 var eyesOut=new PrintWriter(file("eyes.csv"));eyesOut.println("total,side,artX,modelX,artBand,modelBand");
 var eyePanel=page(1020,924);var eg=draw(eyePanel);int ei=0;
 var strip=page(1200,390);var sg=draw(strip);
 var sheet=page(1200,1220);
 var g=draw(sheet);
 String[] labels={"正面原画","Live2D","表示パーツ"};
 g.setColor(new Color(22,47,70));g.fillRect(0,0,1200,45);
 g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,20));
 for(int j=0;j<3;j++)g.drawString(labels[j],145+400*j,30);
 var eyes=new HashMap<String,double[]>();
 for(var line:Files.readAllLines(file("../../bone/v1-fit/anchors.csv").toPath())){
  var r=line.split(",",-1);
  if(r[1].equals("turn-v3")&&r[4].startsWith("eye."))eyes.put(r[0]+r[4].substring(4),new double[]{Double.parseDouble(r[9]),Double.parseDouble(r[10]),r[11].isEmpty()?Double.NaN:Double.parseDouble(r[11]),r[12].isEmpty()?Double.NaN:Double.parseDouble(r[12])});
 }
 var noise=new PrintWriter(file("seams.csv"));
 noise.println("total,referencePeaks,oldPeaks,newPeaks,referenceDots,oldDots,newDots");
 var out=new PrintWriter(file("frames.csv"));var shape=new PrintWriter(file("boundary.csv"));
 shape.println("total,source,y,skinLeft,skinRight,skinPixels,hairLeft,hairRight,hairPixels");
 out.println("total,seconds,id,offset,headMAE,headStep,jawMAE,eyeR,eyeL,fringe,templeR,templeL,longR,longL,backR,backL,browR,browL,neck");
 BufferedImage prev=null;
 for(int t=398;t<=494;t++){
  String[] row=frames.get(t+1).split(",");
  String id=row[5];Ref ref=refs.get(id);
  if(!cache.containsKey(id))cache.put(id,ref.read());
  var a=cache.get(id);var b=ImageIO.read(new File("v"+t+".png"));
  for(String side:new String[]{"R","L"}){
   var eye=eyes.get(t+side);
   eyesOut.printf("%d,%s,%s,%.3f,%s,%d%n",t,side,Double.isNaN(eye[2])?"":eye[2],iris.get(t+side)[0],Double.isNaN(eye[2])?"":Integer.toString(band(a,eye[2],eye[3])),band(b,iris.get(t+side)[0],iris.get(t+side)[1]));
  }
  var pre=ImageIO.read(new File("before"+t+".png"));
  sg.setColor(new Color(22,47,70));sg.fillRect(0,0,1200,50);sg.setColor(Color.WHITE);sg.setFont(new Font("Meiryo",1,16));
  sg.drawString(row[4]+" 秒     F"+t+"     "+id+"    "+(row[6].equals("0")?"同時刻":"近接原画 "+row[6]+" コマ"),12,20);
  int dx=0;
  for(var im:new BufferedImage[]{a,pre,b}){
   sg.drawString(new String[]{"正面原画","改訂9","改訂10"}[dx/300],dx+110,43);
   sg.drawImage(im,dx,50,dx+300,390,106,35,406,375,null);dx+=300;
  }
  sg.drawString("表示パーツの推定",985,43);sg.setColor(bg);sg.fillRect(900,50,300,340);
  sg.drawImage(ImageIO.read(new File("mask"+t+".png")),930,60,240,320,null);
  ImageIO.write(strip,"png",new File("turn"+(t-398)+".png"));
  if(t==421||t==470||t==462||t==445||t==492)ImageIO.write(strip,"png",file("F"+t+".png"));
  if(Set.of(421,445,462,470,492).contains(t)){
   int top=ei++*184;
   eg.setColor(new Color(23,52,74));eg.fillRect(0,top,1020,36);eg.setColor(Color.WHITE);eg.setFont(new Font("Meiryo",1,17));
   eg.drawString(String.format("%.3f 秒    F%d    %s       原画                                      Live2D", (t-398)/30.,t,id),15,top+25);
   int mid=256+(int)Math.round((eyes.get(t+"R")[0]+eyes.get(t+"L")[0])/2);
   eg.drawImage(a,0,top+36,508,top+182,mid-68,116,mid+68,155,null);
   eg.drawImage(b,512,top+36,1020,top+182,mid-68,116,mid+68,155,null);
  }
  for(int j=0;j<2;j++){
   var img=j==0?a:b;
   for(int y:new int[]{48,72,112,120,128,135,142,148,154,160,168,188,208,228,246}){
    int l=999,r=-999,k=0,u=999,v=-999,z=0;
    for(int x=-115;x<=115;x++){
     int c=img.getRGB(x+256,y+45),red=c>>16&255,blue=c&255,green=c>>8&255;
     if(red>145&&red-blue>20&&red-green>10){l=Math.min(l,x);r=x;k++;}
     if(blue-red>9&&red<132&&green<135){u=Math.min(u,x);v=x;z++;}
    }
    shape.println(t+","+(j==0?"art":"model")+","+y+","+(k>0?l+","+r:",")+","+k+","+(z>0?u+","+v:",")+","+z);
   }
  }
  out.print(t+","+row[4]+","+id+","+row[6]+","+mae(a,b,-116,-9,232,204)+","+(prev==null?"":mae(prev,b,-116,0,232,227)));
  int ex=(int)Math.round((eyes.get(t+"R")[0]+eyes.get(t+"L")[0])*.5);
  noise.println(t+","+seams(a,ex)+","+seams(pre,ex)+","+seams(b,ex)+","+jawSpikes(a,ex)+","+jawSpikes(pre,ex)+","+jawSpikes(b,ex));
  out.print(","+mae(a,b,ex-52,111,104,42));
  for(String side:new String[]{"R","L"}){
   var eye=eyes.get(t+side);out.print(","+mae(a,b,(int)Math.round(eye[0])-18,87,36,23));
  }
  out.print(","+mae(a,b,ex-35,27,70,61));
  for(int[] rect:new int[][]{{-68,64,44,71},{28,64,44,71},{-69,154,55,93},{14,154,55,93},{-105,85,40,105},{65,85,40,105}})out.print(","+mae(a,b,rect[0],rect[1],rect[2],rect[3]));
  for(String side:new String[]{"R","L"})out.print(","+mae(a,b,(int)Math.round(eyes.get(t+side)[0])-14,74,28,13));
  out.println(","+mae(a,b,-24,146,53,34));prev=b;
  if(t==421||t==446||t==470){
   int m=t==421?0:t==446?1:2,top=45+365*m;
   g.setColor(new Color(24,56,79));g.drawString(String.format("%.3f 秒     F%d     %s", (t-398)/30.,t,id+(t==446?"  (原画 −1コマ)":"")),12,top+24);
   for(int col=0;col<3;col++){
    int x=col*400;var im=col==0?a:col==1?b:ImageIO.read(new File("mask"+t+".png"));
    int sx=col==2?40:156,sy=col==2?78:84,w=col==2?400:200,h=col==2?330:165;
    g.drawImage(im,x,top+30,x+400,top+360,sx,sy,sx+w,sy+h,null);
   }
  }
 }
 sg.dispose();noise.close();out.close();shape.close();eyesOut.close();eg.dispose();ImageIO.write(eyePanel,"png",file("eyes.png"));
 String[] types={"前髪・頭頂","短い横髪・こめかみ","長い横髪","後ろ髪","眉","首・顎の影"};
 int[] col={0x9676d7,0xe77245,0x1ba899,0x364567,0xc12666,0xf3c14a};
 g.setFont(new Font("Meiryo",1,16));int x=23;
 for(int j=0;j<types.length;j++){
  g.setColor(new Color(col[j]));g.fillRect(x,1167,18,18);g.setColor(new Color(24,56,79));g.drawString(types[j],x+25,1183);x+=g.getFontMetrics().stringWidth(types[j])+81;
 }
 g.dispose();ImageIO.write(sheet,"png",file("anatomy.png"));
 }
 static int seams(BufferedImage im,int ex){
  int count=0;
  for(int y=45+28;y<45+73;y++)for(int x=256+ex-34;x<256+ex+34;x++){
   int v=im.getRGB(x,y)>>16&255;
   for(int[] d:AXES){
    int a=im.getRGB(x-d[0],y-d[1])>>16&255,b=im.getRGB(x+d[0],y+d[1])>>16&255;
    if(Math.max(a,b)<103 && v-Math.max(a,b)>=19){count++;break;}
   }
  }
  return count;
 }
 static final int[][] AXES={{2,0},{0,2},{2,-1},{2,1}};
 static int jawSpikes(BufferedImage im,int ex){
  int total=0;
  for(int x=256+ex-29;x<256+ex+29;x++)for(int y=45+125;y<45+149;y++){
   int v=im.getRGB(x,y)>>16&255;
   int a=im.getRGB(x-1,y)>>16&255,b=im.getRGB(x+1,y)>>16&255;
   int u=im.getRGB(x,y-1)>>16&255,w=im.getRGB(x,y+1)>>16&255;
   if(v<158 && Math.min(a,b)>v+30 && Math.min(u,w)>v+30)total++;
  }
  return total;
 }
 static int band(BufferedImage im,double x,double y){int[] heights=new int[5];for(int i=-2;i<=2;i++)for(int j=-7;j<=7;j++){int c=im.getRGB(256+(int)Math.round(x)+i,45+(int)Math.round(y)+j);if((c>>16&255)<182&&(c&255)+12>(c>>16&255))heights[i+2]++;}Arrays.sort(heights);return heights[2];}
 static String mae(BufferedImage a,BufferedImage b,int x,int y,int w,int h){
  long d=0;
  for(int u=256+x;u<256+x+w;u++)for(int v=45+y;v<45+y+h;v++)d+=diff(a.getRGB(u,v),b.getRGB(u,v));
  return String.format("%.3f",d/(3.*w*h));
 }
}
