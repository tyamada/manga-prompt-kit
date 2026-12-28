import java.awt.*;
import java.io.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Evidence {
 public static void main(String[]args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));
 var page=new BufferedImage(1264,1510,BufferedImage.TYPE_INT_RGB);
 var g=page.createGraphics();g.setColor(new Color(0x132134));g.fillRect(0,0,1264,1510);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.setFont(new Font("Meiryo",1,18));
 String[] name={"正面原画","改訂67","改訂68","改訂67の一部を非表示"};
 for(int i=0;i<4;i++){g.setColor(new Color(i==2?0x75e4ce:0xffffff));g.drawString(name[i],i*316+14,30);}
 int y=46;
 for(int[] row:new int[][]{{35,225,325,0},{64,228,325,0},{50,306,119,3},{102,387,112,14},{103,387,112,14},{191,321,306,10}}){
 int k=row[0],x=row[1],z=row[2],off=row[3];
 var art=rows.get(k+1).split(",");
 for(int i=0;i<4;i++){
 String f=k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(66+i)+"_"+k/2+".png";
 Path p=i==0?Path.of("../v1-turn-r13/hair-art/"+art[1]+"-plain.png"):i==3?Path.of(args[1],"off"+off+"_"+k+".png"):Path.of(args[i-1],f);
 var im=ImageIO.read(p.toFile());int l=i*316+4;
 g.drawImage(im,l,y,l+308,y+202,x,z,x+154,z+101,null);
 String desc=off==0?"輪郭補正":off==3?"分け目の層":off==14?"眉の細部補正":"顔向き補完層";
 g.setColor(Color.white);g.drawString(i==3?desc+"を非表示":String.format(java.util.Locale.ROOT,"%.3f s",k/60.+(i==0?Double.parseDouble(art[2])/30:0)),l+8,y+227);
 }
 y+=243;
 }
 g.dispose();ImageIO.write(page,"png",new File("evidence.png"));
 }}
