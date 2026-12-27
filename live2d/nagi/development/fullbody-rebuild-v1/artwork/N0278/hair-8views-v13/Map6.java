import java.io.*;import java.awt.*;import java.awt.image.*;import javax.imageio.*;
class Map6 extends Locks{
 public static void main(String[] args)throws Exception{
 for(int v=12;v<=13;v++){
 var im=new BufferedImage(1200,640,1);var g=page(im);
 for(int i=0;i<8;i++){int a=i%4*300,b=i/4*320;
 var m=v==12?old(i,"stack"):ImageIO.read(new File(root,"stack/"+dirs[i]+".png"));
 g.drawImage(m,a,b,a+300,b+320,170,40,470,360,null);
 }
 for(String l:java.nio.file.Files.readAllLines(new File(root,"points.csv").toPath()).subList(1,java.nio.file.Files.readAllLines(new File(root,"points.csv").toPath()).size())){
 String[] p=l.split(",");if(Integer.parseInt(p[1])!=v||Math.abs(Integer.parseInt(p[2]))!=4)continue;
 int i=java.util.Arrays.asList(dirs).indexOf(p[0]);
 g.setColor(p[2].startsWith("-")?Color.red:Color.cyan);
 g.fillRect(i%4*300+Integer.parseInt(p[3])-170,i/4*320+Integer.parseInt(p[4])-40,2,2);}
 save(im,"fine-v"+v);
 }}}
