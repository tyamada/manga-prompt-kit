import java.io.File;
import javax.imageio.ImageIO;
class Outer28 {
 public static void main(String[] args)throws Exception{
  System.out.println("frame,side,guideRows,missingRows,extraRows,darkInBare,brightOnRear,opaqueBackground");
  for(int f:new int[]{6,12,24,27,30,48,60}){
   String file=String.format("/f%03d.png",f);
   var ref=ImageIO.read(new File("full"+file));
   var stack=ImageIO.read(new File("composite"+file));
   var bare=ImageIO.read(new File("bare"+file));
   var back=ImageIO.read(new File("layers/back"+file));
   for(int side=0;side<2;side++){
    int rows=0,miss=0,extra=0,stray=0,bright=0,bg=0;
    for(int y=610;y<ref.getHeight();y++){
     int r=0,s=0;
     for(int d=0;d<123;d++){
      int x=side==0?d:ref.getWidth()-1-d;
      int a=ref.getRGB(x,y),b=back.getRGB(x,y);
      if((a>>8&255)<135)r++;
      if((stack.getRGB(x,y)>>8&255)<135)s++;
      if(b!=0&&(bare.getRGB(x,y)>>8&255)<135)stray++;
      if(b!=0&&(b>>8&255)>=229)bright++;
      if(b==0xfff1f6fa)bg++;
     }
     if(r>=4)rows++;
     if(r>=4&&s<4)miss++;
     if(r<4&&s>=4)extra++;
    }
    System.out.printf("%d,%d,%d,%d,%d,%d,%d,%d%n",f,side,rows,miss,extra,stray,bright,bg);
   }
  }
 }
}
