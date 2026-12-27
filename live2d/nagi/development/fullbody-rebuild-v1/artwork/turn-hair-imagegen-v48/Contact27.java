import javax.imageio.ImageIO;
import java.io.File;
class Contact27 {
 public static void main(String[] args)throws Exception{
  System.out.println("frame,changes,xMin,xMax,yMin,yMax,removed,removedDark,brightCovered");
  for(int f:new int[]{6,12,24,27,30,48,60}){
   String name=String.format("/f%03d.png",f);
   var ref=ImageIO.read(new File("full"+name));
   var before=ImageIO.read(new File("../turn-hair-imagegen-v47/layers/long"+name));
   var after=ImageIO.read(new File("layers/long"+name));
   var composite=ImageIO.read(new File("composite"+name));
   int count=0,x0=999,x1=0,y0=999,y1=0,removed=0,dark=0,covered=0;
   for(int y=0;y<ref.getHeight();y++)for(int x=0;x<ref.getWidth();x++){
    int p=before.getRGB(x,y),q=after.getRGB(x,y);
    if(p==q)continue;
    count++;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);
    int g=ref.getRGB(x,y)>>8&255;
    if((q>>>24)==0){removed++;if(g<150)dark++;}
    else if(g>=229)covered++;
    boolean cheek=(f==27||f==30)&&x>=218&&x<277&&y>=295&&y<424;
    boolean collar=f==48&&x>226&&x<281&&y>=510&&y<655;
    if(cheek){
     if((q>>>24)==0){
      if(Audit.hair(ref.getRGB(x,y)) || composite.getRGB(x,y)!=ref.getRGB(x,y))throw new AssertionError("cleared "+x+","+y);
     }else{
      int guide=ref.getRGB(x,y);
      if(!Audit.hair(guide)||p==0)throw new AssertionError("tone "+x+","+y);
      for(int s:new int[]{0,8,16})if(Math.abs(((q>>s)&255)-((guide>>s)&255))>Math.abs(((p>>s)&255)-((guide>>s)&255)))throw new AssertionError("color "+x+","+y);
     }
    }else if(!collar || q!=ref.getRGB(x,y) || !Audit.hair(q) || g>=151)throw new AssertionError("collar "+x+","+y);
   }
   if(count==0)x0=x1=y0=y1=-1;
   System.out.printf("%d,%d,%d,%d,%d,%d,%d,%d,%d%n",f,count,x0,x1,y0,y1,removed,dark,covered);
  }
 }
}
