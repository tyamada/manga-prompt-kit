import javax.imageio.ImageIO;
import java.io.File;
class Neck31{
 public static void main(String[] args)throws Exception{
  var guide=ImageIO.read(new File("full/f000.png"));
  var old=ImageIO.read(new File("../turn-hair-imagegen-v51/composite/f000.png"));
  System.out.println("version,paleOverDark,brightOverNeck,changedUpperRowsPixels,changedChinPixels");
  for(int v:new int[]{51,52}){
   var p=ImageIO.read(new File("../turn-hair-imagegen-v"+v+"/composite/f000.png"));
   int hair=0,skin=0,top=0,chin=0;
   for(int y=0;y<510;y++)for(int x=0;x<p.getWidth();x++){
    int a=guide.getRGB(x,y),b=p.getRGB(x,y);
    if(b!=old.getRGB(x,y)){
     if(y<438)top++;
     if(x>=365&&x<=426&&y>=420&&y<=448)chin++;
    }
    if(x<426||x>=468||y<438||y>=467||(b>>8&255)<229)continue;
    if((a>>8&255)<135)hair++;
    else if((a>>8&255)<220)skin++;
   }
   System.out.printf("%d,%d,%d,%d,%d%n",v,hair,skin,top,chin);
  }
 }
}
