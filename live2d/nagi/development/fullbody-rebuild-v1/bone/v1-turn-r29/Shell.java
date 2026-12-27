package fresh;
import javax.imageio.*;
import java.io.*;
import java.nio.file.*;
public class Shell {
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 try(var out=new PrintWriter(d.resolve("shell.csv").toFile())){
 out.println("frame,offset,version,y,left,right");
 for(int i=0;i<97;i++){
 if(args.length==2&&i!=23&&i!=72&&i!=48)continue;
 var f=rows.get(i+1).split(",");
 for(int j=0;j<(args.length==2?2:3);j++){
 var im=ImageIO.read(j==0?d.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile():new File((j==1?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
 for(int y=20;y<=165;y+=5){
 int l=780,r=0;for(int x=0;x<780;x++)if(Hair.hair(im.getRGB(x,y*3))){l=Math.min(l,x);r=x;}
 out.printf(java.util.Locale.ROOT,"%d,%s,%s,%d,%.2f,%.2f%n",i,f[3],new String[]{"art","28","29"}[j],y,(l-390)/3.,(r-390)/3.);
 }
 }
 }
 }
 }
}
