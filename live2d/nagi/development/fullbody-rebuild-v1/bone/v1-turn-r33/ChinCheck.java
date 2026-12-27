package fresh;
import javax.imageio.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
public class ChinCheck{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("face.csv"));
 try(var o=new PrintWriter(d.resolve("chin-check.csv").toFile())){
 o.println("frame,art,rev32,rev33");
 for(int i=0;i<97;i++){
 var f=rows.get(i+1).split(",");o.print(i);
 for(int j=0;j<3;j++){
 var im=ImageIO.read(j==0?d.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile():new File((j==1?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
 int low=0;
 for(int x=(int)Math.ceil(390+3*Double.parseDouble(f[14+j*14]));x<=390+3*Double.parseDouble(f[15+j*14]);x++){
 if(!FaceEdge.skin(im.getRGB(x,409),409))continue;
 int last=409;
 for(int y=410;y<468;y++){
 if(FaceEdge.skin(im.getRGB(x,y),y))last=y;
 if(y-last>3||y-last>0&&y>425)break;
 }
 if(last<467)low=Math.max(low,last+1);
 }
 o.printf(Locale.ROOT,",%.3f",low/3.);
 }
 o.println();
 }
 }
 }
}
