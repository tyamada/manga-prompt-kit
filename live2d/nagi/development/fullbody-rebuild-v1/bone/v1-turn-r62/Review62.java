import javax.imageio.ImageIO;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.util.*;
class Review62 {
 public static void main(String[] args)throws Exception{
 var root=Path.of(args[0]);var rows=Files.readAllLines(root.resolve("overall.csv"));
 for(int k=0;k<=192;k++){
 var row=rows.get(k+1).split(",");
 var panel=new BufferedImage(1920,1000,BufferedImage.TYPE_INT_RGB);
 var g=panel.createGraphics();
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.setColor(new Color(0xe5edf5));g.fillRect(0,0,1920,1000);
 g.setColor(new Color(0x152132));g.fillRect(0,0,1920,68);
 var names=new String[]{"正面原画  "+row[1],"改訂61","改訂62"};
 for(int col=0;col<3;col++){
 String file=k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(col==1?61:62)+"_"+(k/2)+".png";
 var path=col==0?root.resolve("../v1-turn-r13/hair-art/"+row[1]+"-plain.png"):Path.of(col==1?System.getProperty("prior"):".",file);
 var image=ImageIO.read(path.toFile());
 int x=640*col;
 g.drawImage(image,x,68,x+640,1000,70,0,710,932,null);
 g.setFont(new Font("Meiryo",1,26));g.setColor(new Color(col==2?0x84e9cd:0xffffff));
 g.drawString(names[col],x+25,45);
 double seconds=k/60.+(col==0?Double.parseDouble(row[2])/30.:0);
 g.drawString(String.format(Locale.ROOT,"%.3f s",seconds),x+482,45);
 if(col>0){g.setColor(new Color(0x8294af));g.drawLine(x,0,x,999);}
 }
 g.dispose();
 ImageIO.write(panel,"png",Path.of("panel"+k+".png").toFile());
 }
 }
}
