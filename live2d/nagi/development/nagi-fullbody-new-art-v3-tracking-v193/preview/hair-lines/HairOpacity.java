import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;
public class HairOpacity {
    public static void main(String[] args) throws Exception {
        try (var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
             var model=moc.instantiateModel()) {
            var samples=Files.readAllLines(Path.of(args[1]));
            var controls=Arrays.stream(samples.get(0).split(",")).map(model::findParameterView)
                .map(Objects::requireNonNull).toList();
            var draw=model.getDrawables();
            var ids=Arrays.asList(draw.getIds());
            var parts=new ArrayList<Integer>();
            for(String id:List.of("TurnLock0","TurnLock1","TurnCloth0","TurnCloth1","TurnCheekLockLeft","TurnCheekLockRight"))
                parts.add(ids.indexOf(id));
            System.out.println("F,TurnLock0,TurnLock1,TurnCloth0,TurnCloth1,TurnCheekLockLeft,TurnCheekLockRight");
            for(int n=1;n<samples.size();n++){
                var vals=samples.get(n).split(",");
                for(int i=0;i<vals.length;i++)controls.get(i).setValue(Float.parseFloat(vals[i]));
                model.update();
                var row=new StringJoiner(",");
                for(int idx:parts){
                    row.add(Float.toString(draw.getOpacities()[idx]));

                }
                System.out.println((n-1)+","+row);
            }
        }
    }
}
