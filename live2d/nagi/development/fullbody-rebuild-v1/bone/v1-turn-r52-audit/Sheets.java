package fresh;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
import java.nio.file.*;
class Sheets extends Baseline{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var o=d.resolve("../v1-turn-r52-audit");var r=Files.readAllLines(d.resolve("overall.csv"));
 var sheet=new BufferedImage(5*326,7*252,1);var g=sheet.createGraphics();
 var detail=new BufferedImage(1080,6*422,1);var p=detail.createGraphics();
 int index=0,h=0;
 for(int k=0;k<=192;k++){
 var a=r.get(k+1).split(",");if(Double.parseDouble(a[2])!=0)continue;
 var ar=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+a[1]+"-plain.png").toFile());var li=ImageIO.read(new File(file(k).replace("mid51","mid52")));
 int x=(index%5)*326,y=(index/5)*252;
 for(var im:new BufferedImage[]{ar,li}){
 g.setColor(Color.LIGHT_GRAY);g.fillRect(x,y,324,124);g.drawImage(im,x,y,x+324,y+124,120,115,660,322,null);
 g.setColor(Color.YELLOW);g.drawString(String.format("%.3f",k/60.),x+4,y+16);y+=125;}
 index++;
 if(k==46||k==76||k==144||k==188||k==64||k==160){
 int left=k==76?195:k==144||k==160?280:k==188?230:338,top=k==188?128:214;
 int j=0;for(var im:new BufferedImage[]{ar,li}){
 int xx=j++*540,yy=h*422;p.setColor(Color.WHITE);p.drawString(String.format("%.3f s   %s    y=%d...%d",k/60.,j==1?"Art":"Live2D",top,top+200),xx+10,yy+15);
 p.drawImage(im,xx,yy+20,xx+536,yy+420,left,top,left+268,top+200,null);
 p.setColor(Color.YELLOW);for(int u=250;u<=400;u+=50)if(u>=top&&u<top+200){p.drawLine(xx,yy+20+2*(u-top),xx+12,yy+20+2*(u-top));p.drawString(""+u,xx+14,yy+23+2*(u-top));}
 }h++;
 }}
 g.dispose();p.dispose();ImageIO.write(sheet,"png",o.resolve("sheet.png").toFile());ImageIO.write(detail,"png",o.resolve("detail.png").toFile());
 }}
