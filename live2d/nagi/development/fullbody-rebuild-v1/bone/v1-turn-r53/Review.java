package fresh;
import java.nio.file.*;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
class Review extends Baseline{
 public static void main(String[]args)throws Exception{
 var d=Path.of(args[0]);var r=Files.readAllLines(d.resolve("../v1-turn-r52/overall.csv"));var im=new BufferedImage(1000,1210,1);
 var g=im.createGraphics();g.setColor(new Color(0x172437));g.fillRect(0,0,1000,1210);
 g.setFont(new Font("Meiryo",1,18));g.setColor(Color.white);
 int i=0;
 for(var line:new int[][]{{34,244,226},{128,358,220},{24,408,270},{46,379,300},{160,253,270}}){
 int k=line[0],x=line[1],y=line[2],top=i++*241;
 var ar=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+r.get(k+1).split(",")[1]+"-plain.png").toFile());
 var a=ImageIO.read(new File(System.getProperty("prior"),file(k)));var b=ImageIO.read(new File(file(k).replace("mid52","mid53")));
 int j=0;for(var src:new BufferedImage[]{ar,a,b}){
 int l=7+j*331;g.drawString(String.format("%.3f 秒   ",k/60.)+new String[]{"原画","改訂52","改訂53"}[j++],l+4,top+23);
 g.drawImage(src,l,top+31,l+324,top+239,x,y,x+162,y+104,null);
 }}
 g.dispose();ImageIO.write(im,"png",d.resolve("review.png").toFile());
 }}
