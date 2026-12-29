package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
class PixelGuard {
 public static void main(String[] args)throws Exception{
  try(var log=new PrintWriter(Path.of(args[0],"pixels.csv").toFile())){
   log.println("sample,pixels,minX,minY,maxX,maxY,outside");
   for(int i=0;i<=168;i++){
    var a=ImageIO.read(new File("before"+i+".png"));var b=ImageIO.read(new File("after"+i+".png"));
    int n=0,l=512,t=1024,r=-1,d=-1,bad=0;
    for(int y=0;y<1024;y++)for(int x=0;x<512;x++)if(a.getRGB(x,y)!=b.getRGB(x,y)){
     l=Math.min(l,x);t=Math.min(t,y);r=Math.max(r,x);d=Math.max(d,y);n++;
     if(y<275||x>=224||y>=566)bad++;
    }
    log.println(i+","+n+","+(n==0?"-1,-1":l+","+t)+","+r+","+d+","+bad);
   }
  }
 }
}
