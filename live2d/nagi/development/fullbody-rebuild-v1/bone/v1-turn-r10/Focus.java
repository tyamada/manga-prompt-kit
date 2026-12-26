package fresh;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;
public class Focus {
 public static void main(String[] args)throws Exception{
  int[][] samples={{421,88,40},{470,112,61},{470,125,116},{492,98,65},{493,98,65}};
  String[] labels={"前髪の境界","画面左の眉","頬と顎","正面への復帰","正面への復帰"};
  String[] columns={"正面原画","改訂9","改訂10"};
  var out=new BufferedImage(1280,1326,BufferedImage.TYPE_INT_RGB);
  var g=out.createGraphics();
  g.setColor(new Color(19,39,56));g.fillRect(0,0,out.getWidth(),out.getHeight());
  g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  for(int i=0;i<5;i++){
   int[] s=samples[i];int t=s[0],y=i*264;
   var im=ImageIO.read(new File("turn"+(t-398)+".png"));
   g.setFont(new Font("Meiryo",1,18));g.setColor(new Color(143,231,213));
   g.drawString(String.format(java.util.Locale.ROOT,"%.3f 秒   F%d    %s",(t-398)/30.,t,labels[i]),14,y+27);
   g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",0,16));
   g.drawString(i==4?"近接原画  −1コマ":"同時刻の原画",1090,y+27);
   for(int j=0;j<3;j++){
    int x=8+424*j,sx=j*300+s[1],sy=s[2]+50;
    g.drawImage(im,x,y+36,x+416,y+260,sx,sy,sx+104,sy+56,null);
    g.setColor(new Color(19,39,56));g.fillRect(x,y+36,84,23);
    g.setColor(Color.WHITE);g.drawString(columns[j],x+8,y+54);
   }
  }
  g.dispose();ImageIO.write(out,"png",new File(args[0],"focus.png"));
 }
}
