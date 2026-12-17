import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class EyeSpan {
    public static void main(String[] args) throws Exception {
        try (var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
             var model=moc.instantiateModel()) {
            var samples=Files.readAllLines(Path.of(args[1]));
            var controls=Arrays.stream(samples.get(0).split(",")).map(model::findParameterView)
                .map(Objects::requireNonNull).toList();
            var draw=model.getDrawables();
            var ids=Arrays.asList(draw.getIds());
            var info=model.getCanvasInfo();
            System.out.println("frame,leftWhiteWidth,rightWhiteWidth,leftLashWidth,rightLashWidth");
            for(int n=1;n<samples.size();n++){
                var vals=samples.get(n).split(",");
                for(int i=0;i<vals.length;i++)controls.get(i).setValue(Float.parseFloat(vals[i]));
                model.update();
                System.out.print(n-1);
                for(String id:List.of("TurnWhiteR","TurnWhiteL","TurnLashR","TurnLashL")){
                    var vertices=draw.getVertexPositions()[ids.indexOf(id)];
                    double min=Double.POSITIVE_INFINITY,max=Double.NEGATIVE_INFINITY;
                    for(int i=0;i<vertices.length;i+=2){
                        min=Math.min(min,vertices[i]);
                        max=Math.max(max,vertices[i]);
                    }
                    System.out.printf(Locale.ROOT,",%.4f",(max-min)*info.getPixelsPerUnit()*1.875);
                }
                System.out.println();
            }
        }
    }
}
