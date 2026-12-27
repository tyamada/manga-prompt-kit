import javax.imageio.ImageIO;
import java.io.File;
class Dots {
 public static void main(String[] args)throws Exception{
  System.out.println("version,darkPixels,guideSleeveBrightGaps");
  for(String v:new String[]{"v51","v52"}){
   var p=ImageIO.read(new File("../turn-hair-imagegen-"+v+"/bare/f018.png"));
   var guide=ImageIO.read(new File("full/f018.png"));
   var c=ImageIO.read(new File("../turn-hair-imagegen-"+v+"/composite/f018.png"));
   int count=0,gaps=0;
   for(int y=680;y<830;y++)for(int x=564;x<=586;x++){
    if((p.getRGB(x,y)>>8&255)<165)count++;
    if((guide.getRGB(x,y)>>8&255)<140&&(c.getRGB(x,y)>>8&255)>226)gaps++;
   }
   System.out.println(v+","+count+","+gaps);
  }
 }
}
