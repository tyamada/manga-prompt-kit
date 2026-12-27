package fresh;
import java.io.*;
import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
public class Cheeks{
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]);var frames=Files.readAllLines(dir.resolve("frames.csv"));
 boolean pilot=args.length>1;
 var board=new BufferedImage(720,562,1);var g=board.createGraphics();g.setColor(new Color(229,239,248));g.fillRect(0,0,720,562);g.setColor(new Color(26,51,82));g.setFont(new Font("Meiryo",1,17));
 try(var out=new PrintWriter(pilot?new File("trial.csv"):dir.resolve("cheeks.csv").toFile())){
 out.println("frame,time,offset,side,oldDifference,newDifference,oldLowDifference,newLowDifference");
 for(int i=0;i<97;i++){
 if(pilot&&i!=23&&i!=72)continue;
 String[] f=frames.get(i+1).split(",");
 var art=ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile());
 var old=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png"));
 var now=ImageIO.read(new File((pilot?"Pilot":"ZoomHair")+(398+i)+".png"));
 if(i==23||i==72)for(int j=0;j<3;j++){
 int x=j*240,y=i==23?0:281,l=i==23?349:188;
 g.drawString(f[1]+" s   "+new String[]{"原画","改訂32","改訂33"}[j],x+20,y+25);
 g.drawImage(j==0?art:j==1?old:now,x+2,y+36,x+238,y+278,l,186,l+236,428,null);
 }
 for(int s:new int[]{-1,1}){
 int a=0,b=0,c=0,d=0;
 for(int y=302;y<420;y++)for(int x=0;x<146;x++){
 int X=390+s*x;boolean ref=hair(art.getRGB(X,y));
 if(hair(old.getRGB(X,y))!=ref){a++;if(y>=357)c++;}
 if(hair(now.getRGB(X,y))!=ref){b++;if(y>=357)d++;}
 }
 out.printf(java.util.Locale.ROOT,"%d,%s,%s,%s,%.2f,%.2f,%.2f,%.2f%n",i,f[1],f[3],s<0?"L":"R",a/9.,b/9.,c/9.,d/9.);
 }
 }
 }
 g.dispose();ImageIO.write(board,"png",pilot?new File("trial.png"):dir.resolve("cheeks.png").toFile());
 }
}
