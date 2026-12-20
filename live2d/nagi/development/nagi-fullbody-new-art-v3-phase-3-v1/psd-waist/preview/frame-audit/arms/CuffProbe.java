import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;
public class CuffProbe {
 public static void main(String[] args) throws Exception {
  Locale.setDefault(Locale.ROOT);
  try(var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
      var model=moc.instantiateModel();var rows=Files.lines(Path.of(args[1]))) {
   var controls=Arrays.stream(args[2].split(",")).map(model::findParameterView).toList();
   var draw=model.getDrawables();
   var ids=Arrays.asList(draw.getIds());
   int[] target={ids.indexOf("Cuff_L"),ids.indexOf("Cuff_R"),ids.indexOf("Forearm_L"),ids.indexOf("Forearm_R")};
   var scale=model.getCanvasInfo().getPixelsPerUnit();
   for(String row:(Iterable<String>)rows::iterator){
    String[] a=row.split(",");
    for(int k=0;k<a.length;k++)controls.get(k).setValue(Float.parseFloat(a[k]));
    model.update();
    var vertices=draw.getVertexPositions();
    for(int index:target){
     var out=new StringJoiner(",");
     for(int k=0;k<vertices[index].length;k+=2){
      out.add(Float.toString(320+vertices[index][k]*scale));
      out.add(Float.toString(512-vertices[index][k+1]*scale));
     }
     System.out.println(out);
    }
   }
  }
 }
}
