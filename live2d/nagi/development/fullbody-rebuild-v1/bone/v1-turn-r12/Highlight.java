package fresh;
import com.live2d.sdk.cubism.core.*;
import java.io.*;
import java.nio.file.*;
import java.util.Locale;
public class Highlight {
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);
  Path dir=Path.of(args[0]);
  try(var out=new PrintWriter(dir.resolve("highlight.csv").toFile())){
   out.println("revision,frame,time,highlightScaleY,upperLineScaleY,lowerLineScaleY,bendPx");
   for(int rev=11;rev<=12;rev++){
    var model=CubismMoc.instantiate(Files.readAllBytes(dir.resolve((rev==11?"../v1-turn-r11/":"")+"viewer/Nagi.moc3"))).instantiateModel();
    var param=model.findParameterView("ParamBoneFrame");param.setValue(398);model.update();
    var nose=model.findDrawableView("Nose");
    var a=Measure.mark(nose,3,110);var b=Measure.mark(nose,3,116);
    var c=Measure.mark(nose,3,119);var d=Measure.mark(nose,3,122);
    for(int i=0;i<97;i++){
     param.setValue(398+i);model.update();
     out.printf("%d,%d,%.3f,%.5f,%.5f,%.5f,%.4f%n",rev,i,i/30.,(b.y()-a.y())/6,(c.y()-b.y())/3,(d.y()-c.y())/3,c.x()-(b.x()+d.x())*.5);
    }
   }
  }
 }
}
