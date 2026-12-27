package fresh;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
public class FaceEdge {
 static boolean skin(int c,int y){
  int r=c>>16&255,g=c>>8&255,b=c&255;
  return (c>>>24)>=128&&r-b>16&&r>(y>=390?231:182)&&g>(y>=390?185:125);
 }
 static int[] range(BufferedImage im,int y){
  int a=0,b=0,start=0,last=-1;
  for(int x=186;x<594;x++)if(skin(im.getRGB(x,y),y)){
   if(last<0||x-last>(y>360&&y<399?13:6))start=x;
   last=x;
   if(x-start>b-a){a=start;b=x;}
  }
  return new int[]{a,b};
 }
 static int med(List<Integer> a){Collections.sort(a);return a.get(a.size()/2);}
 static double[] trace(BufferedImage im,BufferedImage panel,int col){
  var f=new double[14];
  int[][] runs=new int[470][];
  for(int y=309;y<469;y++){
   int[] r=runs[y]=range(im,y);
  }
  int k=0;
  for(int y:new int[]{108,114,121,128,135,141})for(int side=0;side<2;side++){
   var t=new ArrayList<Integer>();for(int j=y*3-4;j<=y*3+4;j++)if(runs[j][1]-runs[j][0]>12)t.add(runs[j][side]);
   if(t.isEmpty())throw new AssertionError(y);
   f[k++]=(med(t)-390)/3.;
  }
  var xs=new ArrayList<Integer>();int low=0;int[] end=new int[600];
  for(int x=258;x<522;x++){
   if(x<390+3*f[10]||x>390+3*f[11]||!skin(im.getRGB(x,409),409))continue;
   int y=410;while(y<468&&skin(im.getRGB(x,y),y))y++;
   if(y>=468)continue;
   low=Math.max(low,y);end[x]=y;

  }
  for(int x=258;x<522;x++)if(end[x]>=low-2)xs.add(x);
  f[12]=(med(xs)-390)/3.;f[13]=low/3.;
  for(int y=313;y<low-1;y++)for(int side=0;side<2;side++){
   var z=new ArrayList<Integer>();
   for(int j=y-2;j<=y+2;j++){
    var r=runs[j];
    if(r[1]-r[0]<9||j>429&&(r[0]<runs[423][0]-4||r[1]>runs[423][1]+4))continue;
    z.add(r[side]);
   }
   if(z.size()<3)continue;
   int p=med(z);
   for(int h=-1;h<=1;h++){
    int x=p-180+h,j=y-300;
    if(x>=0&&x<420)panel.setRGB(x,j,col==0x35efe1&&(panel.getRGB(x,j)&0xffffff)==0xffa640?0xffffff:col);
   }
  }
  for(int h=-4;h<=4;h++)panel.setRGB(med(xs)-180+h,low-300,col);
  return f;
 }
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));Files.createDirectories(dir.resolve("face"));
  try(var out=new PrintWriter(dir.resolve("face.csv").toFile())){
   out.print("frame,time,id,offset");
   for(String p:new String[]{"art","v25","v26"})for(String s:"L108 R108 L114 R114 L121 R121 L128 R128 L135 R135 L141 R141 ChinX ChinY".split(" "))out.print(","+p+s);
   out.println();
   for(int i=0;i<97;i++){
    String row=rows.get(i+1).split(",",2)[1];out.print(i+","+row);
    var a=ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+row.split(",")[1]+"-plain.png").toFile());
    var b=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png"));var c=ImageIO.read(new File("ZoomHair"+(398+i)+".png"));
    var pic=new BufferedImage(420,185,1);
    for(int y=0;y<185;y++)for(int x=0;x<420;x++)pic.setRGB(x,y,((c.getRGB(x+180,y+300)&0xfcfcfc)>>2)+0x121c29);
    for(double[] v:new double[][]{trace(a,pic,0xffa640),trace(b,new BufferedImage(420,185,1),1),trace(c,pic,0x35efe1)})
     for(double d:v)out.printf(Locale.ROOT,",%.3f",d);
    ImageIO.write(pic,"png",dir.resolve("face/"+i+".png").toFile());out.println();
   }
  }
 }
}
