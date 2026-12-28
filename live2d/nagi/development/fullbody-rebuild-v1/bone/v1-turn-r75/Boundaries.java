import java.awt.*;
import java.io.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Boundaries {
 public static void main(String[]args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));
 var page=new BufferedImage(948,2240,BufferedImage.TYPE_INT_RGB);
 var g=page.createGraphics();g.setColor(new Color(0x132134));g.fillRect(0,0,948,2240);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.setFont(new Font("Meiryo",1,18));
 String[] name={"正面原画","改訂74","改訂75"};
 for(int i=0;i<3;i++){g.setColor(new Color(i==2?0x75e4ce:0xffffff));g.drawString(name[i],i*316+14,30);}
 int y=46;
 for(int[] row:new int[][]{{1,321,306,10},{2,321,306,10},{3,321,306,10},{4,321,306,10},{6,321,306,10},{8,321,306,10},{188,321,306,10},{189,321,306,10},{190,321,306,10}}){ int k=row[0],x=row[1],z=row[2],off=row[3];
 var art=rows.get(k+1).split(",");
 for(int i=0;i<3;i++){
 String f=k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(73+i)+"_"+k/2+".png";
 Path p=i==0?Path.of("../v1-turn-r13/hair-art/"+art[1]+"-plain.png"):Path.of(args[i-1],f);
 var im=ImageIO.read(p.toFile());int l=i*316+4;
 g.drawImage(im,l,y,l+308,y+202,x,z,x+154,z+101,null);
 String desc=off==0?"輪郭補正":off==3?"分け目の層":off==14?"眉の細部補正":"顔向き補完層";
 g.setColor(Color.white);g.drawString(String.format(java.util.Locale.ROOT,"%.3f s",k/60.+(i==0?Double.parseDouble(art[2])/30:0)),l+8,y+227);
 }
 y+=243;
 }
 g.dispose();ImageIO.write(page,"png",new File("boundaries.png"));
 }}
