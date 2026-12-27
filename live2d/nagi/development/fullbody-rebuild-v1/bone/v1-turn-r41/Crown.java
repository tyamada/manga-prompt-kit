package fresh;
import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
public class Crown{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 var img=new BufferedImage(1400,840,1);var g=img.createGraphics();g.setColor(Color.WHITE);g.fillRect(0,0,1400,840);
 int n=0;
 for(int i=0;i<97;i++){
 var r=rows.get(i+1).split(",");if(!r[3].equals("0"))continue;
 var f=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile());
 int x=n%5*280,y=n/5*120;
 g.setColor(Color.BLACK);g.drawString(""+i,x+4,y+13);
 g.drawImage(f,x+2,y+16,x+278,y+119,305,0,489,69,null);
 for(int a=320;a<=480;a+=10){int col=x+2+(int)((a-305)*1.5);g.setColor(a==400?Color.ORANGE:Color.cyan);g.drawLine(col,y+16,col,y+(a%41==0?30:21));if(a%41==0){g.setColor(Color.black);g.drawString(""+a,col-10,y+13);}}n++;}
 ImageIO.write(img,"png",d.resolve("crowns.png").toFile());}}
