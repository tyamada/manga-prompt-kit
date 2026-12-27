import java.io.File;
import javax.imageio.ImageIO;
class Protect {
 public static void main(String[] args) throws Exception {
  System.out.println("time,changedComposite,changedBack,changedLong,changedShort,changedBangs,changedBare,topUnchangedRows");
  for(int i:new int[]{2,4,8,9,10,16,20}){
   int top=933;
   String row=String.format(java.util.Locale.US,"%.2f",i*.1);
   for(String k:new String[]{"composite","layers/back","layers/long","layers/short","layers/bangs","bare"}){
    String p=String.format("%s/f%03d.png",k,i*3);
    var a=ImageIO.read(new File("../turn-hair-imagegen-v47/"+p));
    var b=ImageIO.read(new File(p));
    int count=0;
    for(int y=0;y<a.getHeight();y++)for(int x=0;x<a.getWidth();x++){
     if(a.getRGB(x,y)==b.getRGB(x,y))continue;
     top=Math.min(top,y);count++;
     if(!(switch(i){case 2 -> x>=570&&x<744&&y>=490&&y<747;case 8 -> x>=66&&x<190&&y>=821;case 16 -> x>=199&&x<336&&y>=510&&y<655;case 4,20 -> x>=200&&x<570&&y>=288&&y<465;default -> x>=218&&x<277&&y>=295&&y<424;}))throw new AssertionError(p+" "+x+" "+y);
    }
    row+=","+count;
   }
   System.out.println(row+","+top);
  }
 }
}
