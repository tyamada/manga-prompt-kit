package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.awt.*;
import java.awt.image.BufferedImage;
public class HalfLongGaps extends Audit {
 static boolean clear(int c){return (c>>>24)<100||skin(c)||((c>>16)&255)>145;}
 static boolean[] mask(BufferedImage a){
  int[] raw=a.getRGB(0,0,W,H,null,0,W);boolean[] m=new boolean[raw.length];
  for(int j=0;j<m.length;j++)m[j]=hair(raw[j]);return m;}
 public static void main(String[] args)throws Exception{
  Path d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
  var panel=new BufferedImage(1080,692,1);var pen=panel.createGraphics();
  pen.setColor(new Color(0xf2f6fa));pen.fillRect(0,0,1080,692);
  pen.setColor(new Color(0x163857));pen.setFont(new Font("Meiryo",1,20));
  try(var out=new PrintWriter(d.resolve("half-long.csv").toFile())){
   out.println("frame,offset,zone,commonPixels,clusters,lostClusters,allPixelsChanged,maxAreaLost,diagonalOnlyLost,changedRGBA,fullyCovered,stillAllLight");
   for(int i=0;i<96;i++){
    int id=0;for(int z=0;z<=96;z++)if(rows.get(z+1).endsWith(",0")&&Math.abs(z-i-.5)<Math.abs(id-i-.5))id=z;
    var row=rows.get(id+1).split(",");row[3]=""+(id-i-.5);
    var art=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+row[2]+"-plain.png").toFile());
    var old=ImageIO.read(new File(System.getProperty("prior"),"mid53_"+i+".png"));var now=ImageIO.read(new File("mid54_"+i+".png"));
    var a=mask(art);var b=mask(old);var c=mask(now);
    if(i==23||i==72){
     int y=i==23?0:346;
     for(int col=0;col<3;col++){
      int x=360*col;pen.drawString(row[1]+" 秒   "+new String[]{"原画","改訂53","改訂54"}[col],x+80,y+27);
      int l=i==23?378:52;
      pen.drawImage(new BufferedImage[]{art,old,now}[col],x+4,y+42,x+356,y+340,l,102,l+352,402,null);
     }}
    for(int side=0;side<2;side++){
     int obscured=0,openWider=0;int left=side==0?185:390, right=left+205;
     boolean[] common=new boolean[a.length];int count=0,clusters=0,lost=0,moved=0,area=0,diag=0,rgba=0;
     for(int y=432;y<923;y++)for(int x=left;x<right;x++){
      int j=y*W+x;
      if(flags(a,j)!=0&&flags(b,j)!=0&&clear(art.getRGB(x,y))&&clear(old.getRGB(x,y))){common[j]=true;count++;}
      if(old.getRGB(x,y)!=now.getRGB(x,y))rgba++;
     }
     int[] q=new int[count+1];
     for(int j=0;j<common.length;j++)if(common[j]){
      q[0]=j;common[j]=false;int n=1;boolean exact=false,near=false,diagonal=true;
      for(int k=0;k<n;k++){
       int cur=q[k];if((flags(b,cur)&2)!=0)diagonal=false;
       if(flags(c,cur)!=0&&clear(now.getRGB(cur%W,cur/W)))exact=true;
       for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){
        int v=cur+dy*W+dx;
        if(dx*dx+dy*dy<=4&&flags(c,v)!=0&&clear(now.getRGB(v%W,v/W)))near=true;
        if(Math.abs(dx)<=1&&Math.abs(dy)<=1&&common[v]){common[v]=false;q[n++]=v;}
       }
      }
      clusters++;if(!exact)moved++;
      if(!near){
       int m=q[0];int visible=0;for(int l=0;l<n;l++)if(clear(now.getRGB(q[l]%W,q[l]/W)))visible++;System.out.println("OPEN,"+i+","+m%W+","+m/W+","+n+","+visible);System.out.println(i+","+m%W+","+m/W+","+n+","+Integer.toHexString(art.getRGB(m%W,m/W))+","+Integer.toHexString(old.getRGB(m%W,m/W))+","+Integer.toHexString(now.getRGB(m%W,m/W)));
       if(visible==0)obscured++;if(visible==n)openWider++;lost++;area=Math.max(area,n);if(diagonal)diag++;}
     }
     out.println(i+","+row[3]+","+side+","+count+","+clusters+","+lost+","+moved+","+area+","+diag+","+rgba+","+obscured+","+openWider);
    }
   }
  }
  pen.dispose();
 }
}
