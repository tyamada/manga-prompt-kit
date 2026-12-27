import javax.imageio.ImageIO;
import java.io.File;
class Edge26 {
 public static void main(String[] args)throws Exception{
  System.out.println("version,frame,guideRows,weakRows,meanGreenError,peakGreenJump");
  for(int f:new int[]{36,39})for(int v:new int[]{42,43}){
   String path=String.format("/f%03d.png",f);
   var src=ImageIO.read(new File("full"+path));
   var bare=ImageIO.read(new File("../turn-hair-imagegen-v"+v+"/bare"+path));
   int rows=0,weak=0,err=0,last=-1,jump=0;
   for(int y=790;y<858;y++){
    int min=255,b=255;
    for(int x=568;x<=604;x++){
     min=Math.min(min,src.getRGB(x,y)>>8&255);
     b=Math.min(b,bare.getRGB(x,y)>>8&255);
    }
    if(min>=130)continue;
    rows++;
    if(b>=130)weak++;
    err+=Math.abs(b-min);
    if(last>=0)jump=Math.max(jump,Math.abs(b-last));
    last=b;
   }
   System.out.printf(java.util.Locale.US,"%d,%d,%d,%d,%.2f,%d%n",v,f,rows,weak,(double)err/rows,jump);
  }
 }
}
