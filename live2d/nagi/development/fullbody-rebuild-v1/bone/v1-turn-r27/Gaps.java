package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
public class Gaps{
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);
  var model=com.live2d.sdk.cubism.core.CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  for(int f:new int[]{407,415,445,462,470,478}){model.findParameterView("ParamBoneFrame").setValue(f);model.update();System.out.println(f+" "+model.findDrawableView("Under_Back_R").getOpacity()+" "+model.findDrawableView("Under_Back_L").getOpacity());}
  try(var out=new PrintWriter(dir.resolve("gaps.csv").toFile())){
   out.println("frame,revision,headPx2,leftPx2,browPx2");
   for(int i=0;i<97;i++)for(int rev:new int[]{26,27}){
    var im=ImageIO.read(new File((rev==26?"ZoomOld":"Zoom")+"Hair"+(398+i)+".png"));
    int n=0,l=0,b=0;
    for(int y=75;y<345;y++)for(int x=237;x<543;x++)if((im.getRGB(x,y)>>>24)<128){
     n++;if(x<310)l++;if(x>=480&&x<518&&y>226&&y<262)b++;
    }
    out.println(i+","+rev+","+n/9.+","+l/9.+","+b/9.);
   }
  }
 }
}
