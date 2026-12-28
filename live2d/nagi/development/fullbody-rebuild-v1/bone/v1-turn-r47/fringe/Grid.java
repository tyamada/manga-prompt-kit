package fresh;
import java.awt.*;import java.awt.image.*;import javax.imageio.*;import java.io.*;import java.nio.file.*;
class Grid extends Study{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 for(int z=0;z<2;z++){
 var grid=new BufferedImage(1250,7*149,1);var g=grid.createGraphics();int n=0;
 for(int i=0;i<=96;i++){
 var row=rows.get(i+1).split(",");if(!row[3].equals("0"))continue;
 var b=z==1?frame(47,2*i):read(d.resolve("../v1-turn-r13/hair-art/"+row[2]+"-plain.png").toFile());
 int x=n%5*250,y=n/5*149;g.drawImage(b.getSubimage(265,174,249,131),x,y+17,null);g.setColor(Color.WHITE);g.drawString(""+i,x+5,y+13);
 for(int p=300;p<=500;p+=50){g.drawString(""+p,x+p-275,y+13);g.drawLine(x+p-265,y+17,x+p-265,y+21);}
 n++;}
 g.dispose();ImageIO.write(grid,"png",d.resolve("fringe/grid"+z+".png").toFile());}
 }}
