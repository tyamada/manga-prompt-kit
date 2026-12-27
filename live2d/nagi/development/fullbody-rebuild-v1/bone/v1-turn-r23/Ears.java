package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Ears {
 static boolean skin(int c){return (c>>>24)>127&&(c>>16&255)>162&&(c>>16&255)-(c&255)>12;}
 public static void main(String[] args)throws Exception{
  Path root=Path.of(args[0]);var rows=Files.readAllLines(root.resolve("frames.csv"));
  Files.createDirectories(root.resolve("ears"));
  try(var out=new PrintWriter(root.resolve("ears.csv").toFile())){
   out.println("frame,time,id,offset,version,leftSkinPct,rightSkinPct,jawDarkPx2");
   for(int i=0;i<97;i++){
    var r=rows.get(i+1).split(",");
    var im=new BufferedImage(1320,246,1);var g=im.createGraphics();
    g.setColor(new Color(0x16283f));g.fillRect(0,0,1320,246);
    g.setFont(new Font("Meiryo",1,17));
    for(int j=0;j<3;j++){
     File file=j==0?root.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile():new File((j==1?"ZoomOld":"Zoom")+"Hair"+r[0]+".png");
     var a=ImageIO.read(file);
     int x0=440*j;
     g.setColor(Color.WHITE);g.drawString(new String[]{"原画 "+r[2],"改訂22","改訂23"}[j]+"   "+r[1]+" s",x0+10,23);
     g.setColor(new Color(242,246,250));g.fillRect(x0+4,32,432,210);
     g.drawImage(a,x0+4,32,x0+436,242,174,264,606,474,null);
     out.print(i+","+r[1]+","+r[2]+","+r[3]+","+new String[]{"art","22","23"}[j]);
     for(int start:new int[]{195,495}){
      int n=0;
      for(int x=start;x<start+90;x++)for(int y=273;y<372;y++)if(skin(a.getRGB(x,y)))n++;
      out.printf(java.util.Locale.ROOT,",%.3f",100.*n/8910);
     }
     int dark=0;
     for(int x=280;x<500;x++)for(int y=405;y<444;y++){
      int c=a.getRGB(x,y);
      if((c>>>24)>127&&(c>>16&255)<190&&skin(a.getRGB(x,y-5))&&skin(a.getRGB(x,y+5))&&(a.getRGB(x,y+5)>>16&255)>232)dark++;
     }
     out.printf(java.util.Locale.ROOT,",%.3f%n",dark/9.);
    }
    g.dispose();ImageIO.write(im,"png",root.resolve("ears/"+i+".png").toFile());
   }
  }
 }
}
