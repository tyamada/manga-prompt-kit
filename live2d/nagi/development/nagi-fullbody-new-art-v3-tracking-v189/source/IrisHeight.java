import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class IrisHeight {
    public static void main(String[] args) throws Exception {
        try (var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
             var model=moc.instantiateModel()) {
            var samples=Files.readAllLines(Path.of(args[1]));
            var controls=Arrays.stream(samples.get(0).split(",")).map(model::findParameterView)
                .map(Objects::requireNonNull).toList();
            var draw=model.getDrawables();
            var ids=Arrays.asList(draw.getIds());
            int left=ids.indexOf(args[2]+"IrisR"),right=ids.indexOf(args[2]+"IrisL");
            var info=model.getCanvasInfo();
            for(int n=1;n<samples.size();n++){
                var vals=samples.get(n).split(",");
                for(int i=0;i<vals.length;i++)controls.get(i).setValue(Float.parseFloat(vals[i]));
                model.update();
                for(int idx:new int[]{left,right}){
                    var v=draw.getVertexPositions()[idx];
                    double y=(info.getOriginInPixels()[1]-v[9]*info.getPixelsPerUnit())*1.875;
                    System.out.print(y+(idx==left?",":"\n"));
                }
            }
        }
    }
}
