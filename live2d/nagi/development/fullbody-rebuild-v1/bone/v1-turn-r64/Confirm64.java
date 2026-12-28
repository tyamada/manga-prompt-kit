package fresh;
import javax.imageio.ImageIO;
import java.io.*;
import java.nio.file.*;
class Confirm64 extends Audit{
 public static void main(String[] args)throws Exception{
 Path d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("overall.csv"));
 try(var out=new PrintWriter(d.resolve("audit/inspect.csv").toFile())){
 out.println("k,x,y,reference,artRGB,oldRGB,newRGB,alphaArt,alpha63,alpha64,changed,source,nearestLight");
 for(String source:new String[]{"Spaces","Natural","HalfNatural","LongGaps","HalfLongGaps"}){
 for(String line:Files.readAllLines(Path.of(source+".log"))){
 boolean raw=line.startsWith("DETAIL ");if(!raw&&!line.startsWith("OPEN,"))continue;
 String[] a=line.split("[ ,]");if(!raw&&!a[5].equals("0"))continue;
 int k=Integer.parseInt(a[1]);if(!raw)k=2*k+(source.startsWith("Half")?1:0);
 int x=Integer.parseInt(a[2]),y=Integer.parseInt(a[3]);String id=rows.get(k+1).split(",")[1];
 int ref=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+id+"-plain.png").toFile()).getRGB(x,y);
 int old=ImageIO.read(new File(System.getProperty("prior"),(k%2==0?"ZoomHair"+(398+k/2):"mid63_"+k/2)+".png")).getRGB(x,y);
 var image=ImageIO.read(new File((k%2==0?"ZoomHair"+(398+k/2):"mid64_"+k/2)+".png"));
 int now=image.getRGB(x,y),best=999;
 for(int u=-8;u<=8;u++)for(int v=-8;v<=8;v++)if(Natural.clear(image.getRGB(x+u,y+v)))best=Math.min(best,u*u+v*v);
 out.printf("%d,%d,%d,%s,%06x,%06x,%06x,%d,%d,%d,%d,%s,%.3f%n",k,x,y,id,ref&0xffffff,old&0xffffff,now&0xffffff,ref>>>24,old>>>24,now>>>24,now==old?0:1,source,best==999?-1:Math.sqrt(best));
 }}}}}
