import java.io.File;
import javax.imageio.ImageIO;
class Protect {
 public static void main(String[] args) throws Exception {
  System.out.println("time,changedComposite,changedBack,changedLong,changedBare,topUnchangedRows");
  for(int i:new int[]{0,1,5,31,32}){
   int top=933;
   String row=String.format(java.util.Locale.US,"%.2f",i*.1);
   for(String k:new String[]{"composite","layers/back","layers/long","bare"}){
    String p=String.format("%s/f%03d.png",k,i*3);
    var a=ImageIO.read(new File("../turn-hair-imagegen-v36/"+p));
    var b=ImageIO.read(new File(p));
    int count=0;
    for(int y=0;y<a.getHeight();y++)for(int x=0;x<a.getWidth();x++){
     if(a.getRGB(x,y)==b.getRGB(x,y))continue;
     top=Math.min(top,y);count++;
     if(y<476&&!(i==5&&(x>=257&&x<323&&y>=348&&y<413||x>=480&&x<524&&y>=326&&y<369)))throw new AssertionError(p+" "+x+" "+y);
    }
    row+=","+count;
   }
   System.out.println(row+","+top);
  }
 }
}
