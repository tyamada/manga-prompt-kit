package fresh;
import java.io.*;import java.nio.file.*;import javax.imageio.*;import java.awt.*;import java.awt.image.*;import java.util.Locale;
class Detail45{
 public static void main(String[] args)throws Exception{
 var root=Path.of(args[0]);var rows=Files.readAllLines(root.resolve("frames.csv"));
 var sheet=new BufferedImage(1260,1200,1);var gg=sheet.createGraphics();
 for(int i=0;i<97;i++){
 var line=rows.get(i+1).split(",");var im=new BufferedImage(1260,480,1);var g=im.createGraphics();
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.setColor(new Color(0xe3eaf2));g.fillRect(0,0,1260,480);g.setColor(new Color(0x142437));g.fillRect(0,0,1260,56);
 g.setFont(new Font("Meiryo",1,22));g.setColor(Color.WHITE);
 g.drawString("正面原画  "+line[2],90,36);g.drawString("改訂44",580,36);g.setColor(new Color(0x79dfc7));g.drawString("改訂45",995,36);
 for(int k=0;k<3;k++){
 var src=ImageIO.read(k==0?root.resolve("../v1-turn-r13/hair-art/"+line[2]+"-plain.png").toFile():new File(k==1?System.getProperty("prior"):".","ZoomHair"+(398+i)+".png"));
 g.drawImage(src,420*k+2,60,420*k+418,438,182,92,598,470,null);}
 g.setColor(new Color(0x1a3247));g.setFont(new Font("Meiryo",1,19));
 g.drawString(String.format(Locale.ROOT,"%02d / 96    %.3f 秒    ｜    参照原画  %s",i,i/30.,line[3].equals("0")?"同時刻":line[3]+" コマ"),34,467);
 g.dispose();ImageIO.write(im,"png",new File("detail"+i+".png"));
 if(i==23||i==48||i==72){int y=i==23?0:i==48?400:800;gg.drawImage(im,0,y,1260,y+56,0,0,1260,56,null);gg.drawImage(im,0,y+56,1260,y+400,0,136,1260,480,null);}
 }
 gg.dispose();ImageIO.write(sheet,"png",root.resolve("proof.png").toFile());
 }}
