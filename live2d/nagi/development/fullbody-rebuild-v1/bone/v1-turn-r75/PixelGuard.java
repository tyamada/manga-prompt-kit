import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import java.io.PrintWriter;
class PixelGuard {
  public static void main(String[] args)throws Exception{
    Set<Integer> keys=new TreeSet<>();
    for(String line:Files.readAllLines(Path.of("changes.csv")).subList(1,Files.readAllLines(Path.of("changes.csv")).size()))
      keys.add(Integer.parseInt(line.split(",")[1]));
    int identical=0,unexpected=0;
    try(var f=new PrintWriter("pixel-guard.csv")){
      f.println("k,seconds,editedKey,underlayMidpoint,differentRGBA,left,top,right,bottom");
      for(int k=0;k<193;k++){
        var paths=new Path[2];
        for(int i=0;i<2;i++)paths[i]=Path.of(args[i],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(74+i)+"_"+k/2+".png");
        int n=0,l=780,r=-1,t=933,b=-1;
        if(Files.mismatch(paths[0],paths[1])!=-1){
          var p=ImageIO.read(paths[0].toFile());var q=ImageIO.read(paths[1].toFile());
          for(int y=0;y<933;y++)for(int x=0;x<780;x++)if(p.getRGB(x,y)!=q.getRGB(x,y)){
            n++;l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);}
        }
        boolean mid=Set.of(3,5,7,9,189).contains(k);if(n==0)identical++;else if(!keys.contains(k)&&!mid)unexpected++;
        f.printf(Locale.ROOT,"%d,%.4f,%b,%b,%d,%d,%d,%d,%d%n",k,k/60.,keys.contains(k),mid,n,n==0?-1:l,n==0?-1:t,r,b);
      }
    }
    System.out.println("keys="+keys.size()+" identical="+identical+" outside="+unexpected);
  }
}
