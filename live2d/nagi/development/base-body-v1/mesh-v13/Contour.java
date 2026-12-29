import java.io.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;

class Contour {
 static int edge(BufferedImage img, int n, int side) {
  for(int i=0;i<135;i++){
   int x=side==0?n:592+side*(143-i);
   int y=side==0?356+i:n;
   if((img.getRGB(x,y)>>>24)>=128)return side==0?y:x;
  }
  return -1;
 }
 public static void main(String[] args)throws Exception {
  try(var out=new PrintWriter("contour.csv")){
   out.println("pose,axis,reference,v12,v13,absV12,absV13");
   for(String tag:new String[]{"bow-040","turn-023","turn-072"}){
    int side=tag.startsWith("bow")?0:tag.endsWith("023")?1:-1;
    String base=side==0?"bow":side==1?"turn":"right";
    var art=ImageIO.read(new File("../motion-v5/art/"+tag+"-front.png"));
    var prev=ImageIO.read(new File(args[0],base+"-clean.png"));
    var now=ImageIO.read(new File(args[1],base+"-clean.png"));
    for(int n=side==0?450:200;n<=(side==0?734:274);n++){
     if(side==0&&Math.abs(n-592)<82)continue;
     int a=edge(art,n,side),b=edge(prev,n,side),c=edge(now,n,side);
     if(Math.min(a,Math.min(b,c))<0)throw new IOException(tag+" "+n);
     out.println(tag+","+n+","+a+","+b+","+c+","+Math.abs(b-a)+","+Math.abs(c-a));
    }
   }
  }
 }
}
