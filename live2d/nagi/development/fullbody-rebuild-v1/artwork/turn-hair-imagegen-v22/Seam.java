import javax.imageio.ImageIO;
import java.io.File;
class Seam {
 public static void main(String[] args)throws Exception{
  System.out.println("version,side,paleOverDark,visibleDarkReference");
  var ref=ImageIO.read(new File("full/f018.png"));
  for(String v:new String[]{"v21","v22"}){
   var p=ImageIO.read(new File("../turn-hair-imagegen-"+v+"/composite/f018.png"));
   for(int side=0;side<4;side++){
    int count=0,dark=0;
    for(int y=740;y<915;y++)
     for(int x=new int[]{76,191,560,683}[side];x<new int[]{107,226,600,711}[side];x++){
      int a=(ref.getRGB(x,y)>>8)&255,b=(p.getRGB(x,y)>>8)&255;
      if(a<140){dark++;if(b>226)count++;}
     }
    System.out.println(v+","+side+","+count+","+dark);
   }
  }
 }
}
