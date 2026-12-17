import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;
public class EyeGeometry {
    public static void main(String[] args) throws Exception {
        try (var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
             var model=moc.instantiateModel()) {
            var samples=Files.readAllLines(Path.of(args[1]));
            var controls=Arrays.stream(samples.get(0).split(",")).map(model::findParameterView)
                .map(Objects::requireNonNull).toList();
            var draw=model.getDrawables();
            var ids=Arrays.asList(draw.getIds());
            var parts=new ArrayList<Integer>();
            for(String side:List.of("R","L"))
                for(String base:List.of("TurnWhite","TurnIris","TurnLash","TurnRim","TurnFlick"))
                    parts.add(ids.indexOf(base+side));
            for(int n=1;n<samples.size();n++){
                var vals=samples.get(n).split(",");
                for(int i=0;i<vals.length;i++)controls.get(i).setValue(Float.parseFloat(vals[i]));
                model.update();
                var row=new StringJoiner(",");
                for(int idx:parts){
                    row.add(Float.toString(draw.getOpacities()[idx]));
                    for(float z:draw.getVertexPositions()[idx])row.add(Float.toString(z));
                }
                System.out.println(row);
            }
        }
    }
}
