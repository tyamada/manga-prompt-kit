import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
public class Strip{
 public static void main(String[] args)throws Exception{
  var rows=Files.readAllLines(Path.of("frames.csv"));
  var art=Path.of("../v1-turn-r9/eye-art");
  for(int i=0;i<97;i++){
   String[] row=rows.get(1+i).split(",");
   var panel=new BufferedImage(1100,948,1);var g=panel.createGraphics();
   g.setColor(new Color(17,39,60));g.fillRect(0,0,1100,948);
   g.setFont(new Font("Meiryo",1,22));g.setColor(Color.WHITE);
   g.drawString("瀬尾凪　顔の左右往復　　"+row[1]+" 秒　　"+row[2]+"　"+(row[3].equals("0")?"同時刻の原画":"参照原画 "+row[3]+" コマ"),24,35);
   var pair=ImageIO.read(new File("eye/frames/"+i+".png"));
   g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
   for(int j=0;j<4;j++){
    int y=54+j*222;
    g.setColor(new Color(244,246,250));g.fillRect(120,y,960,216);
    g.setColor(Color.WHITE);g.drawString(new String[]{"待機原画","参照原画","改訂10","改訂11"}[j],12,y+114);
    if(j<2)g.drawImage(ImageIO.read(art.resolve((j==0?"N0278":row[2])+".png").toFile()),120,y+18,1080,y+178,0,0,960,160,null);
    else{int sy=(j-2)*144+14;g.drawImage(pair,120,y,1080,y+216,0,sy,480,sy+108,null);}
    g.setColor(new Color(8,165,190));g.fillRect(120,y+117,15,2);g.fillRect(1065,y+117,15,2);
   }
   g.dispose();ImageIO.write(panel,"png",new File(args[0],"eyecomp"+i+".png"));
   if(i==3||i==23||i==72)ImageIO.write(panel,"png",new File("eye/sample"+i+".png"));
  }
 }
}
