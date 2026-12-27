import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import java.io.*;
import javax.imageio.*;
class Sheet {
 public static void main(String[] args)throws Exception{
  var rows=Files.readAllLines(Path.of("manifest.csv")).stream().skip(1).map(t->t.split(","))
   .filter(v->v[1].matches("Hair_.*|Under_(EarBowl|EarHairline|TempleSkin|BangBridge|ShortReverse|LongBehindEar|SideSleeve|WispSleeve)_.*"))
   .sorted(java.util.Comparator.comparing(v->v[1])).toList();
  if(rows.size()!=56)throw new Error();
  var im=new BufferedImage(1440,1710,1);var g=im.createGraphics();
  g.setColor(new Color(0x172942));g.fillRect(0,0,1440,1710);
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  int i=0;
  for(var v:rows){
   int x=i%8*180,y=60+i/8*230+(i>=40?40:0);
   if(i==0||i==40){g.setFont(new Font("Meiryo",1,21));g.setColor(Color.WHITE);g.drawString(i==0?"瀬尾 凪　／　待機原画の髪 40 層　　本人基準の左右・個別に拡大":"新規の補完 16 層　／　のりしろを除く",14,y-13);}
   g.setColor(new Color(i<40?0xe8eff6:0xd8efeb));g.fillRoundRect(x+3,y+2,174,225,10,10);
   var b=ImageIO.read(new File("parts/"+v[2]+"/"+v[1]+".png"));
   double scale=Math.min(148./b.getWidth(),175./b.getHeight());
   int w=(int)(scale*b.getWidth()),h=(int)(scale*b.getHeight());
   g.drawImage(b,x+90-w/2,y+97-h/2,w,h,null);g.setColor(new Color(0x172942));g.setFont(new Font("SansSerif",1,14));
   String name=v[1].substring(v[1].indexOf('_')+1);g.drawString(name,x+90-g.getFontMetrics().stringWidth(name)/2,y+211);i++;
  }
  g.dispose();ImageIO.write(im,"png",new File("preview/hair.png"));
 }
}
