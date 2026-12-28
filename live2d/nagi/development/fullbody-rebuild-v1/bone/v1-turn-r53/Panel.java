package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.*;
class Panel extends Baseline{
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]);var lines=Files.readAllLines(dir.resolve("../v1-turn-r52/overall.csv"));
 for(int k=0;k<=192;k++){
 var row=lines.get(k+1).split(",");String ref=row[1];var ar=ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile());var li=ImageIO.read(new File(file(k).replace("mid52","mid53")));
 var out=new BufferedImage(1920,980,1);var g=out.createGraphics();g.setColor(new Color(0x192334));g.fillRect(0,0,1920,980);g.setFont(new Font("Meiryo",1,22));g.setColor(Color.WHITE);
 var diff=new BufferedImage(780,933,1);
 for(int y=0;y<933;y++)for(int x=70;x<710;x++){int a=ar.getRGB(x,y),b=li.getRGB(x,y);boolean l=hair(a),r=hair(b);
 diff.setRGB(x,y,l&&r?0x546077:l?0x3dd9ef:r?0xff855c:0x222935);}
 for(int j=0;j<3;j++){int x=j*640;
 g.setColor(Color.WHITE);g.drawString(new String[]{String.format("原画 %s   %.3f 秒",ref,k/60.+Double.parseDouble(row[2])/30),String.format("改訂53    %.3f 秒",k/60.),"水色  原画のみ     橙  改訂53のみ"}[j],x+32,33);
 g.setColor(new Color(0xe3e7ec));g.fillRect(x,47,640,933);g.drawImage(new BufferedImage[]{ar,li,diff}[j],x,47,x+640,980,70,0,710,933,null);}
 g.dispose();ImageIO.write(out,"png",new File("panel"+k+".png"));
 if(k==11||k==46||k==144)ImageIO.write(out,"png",dir.resolve("check"+k+".png").toFile());
 }}}
