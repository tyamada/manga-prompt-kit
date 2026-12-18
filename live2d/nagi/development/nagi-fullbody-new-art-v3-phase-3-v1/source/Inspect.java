import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class Inspect {
    public static void main(String[] args) throws Exception {
        try(var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
            var model=moc.instantiateModel()){
            var draw=model.getDrawables();
            var data=Files.readAllLines(Path.of(args[1]));
            var axes=Arrays.stream(args[2].split(",")).map(model::findParameterView).toList();
            float[][] ref=new float[draw.getCount()][];
            for(int k=0;k<data.size();k++){
                var vals=data.get(k).split(",");
                for(int i=0;i<axes.size();i++)axes.get(i).setValue(Float.parseFloat(vals[i]));
                model.update();
                for(int i=0;i<ref.length;i++){
                    float[] p=draw.getVertexPositions()[i];
                    if(k==0){ ref[i]=p.clone();continue; }
                    if(draw.getOpacities()[i]<=0)continue;
                    double max=0;
                    for(int j=0;j<p.length;j+=2)
                        max=Math.max(max,Math.hypot(p[j]-ref[i][j],p[j+1]-ref[i][j+1]));
                    System.out.printf(Locale.ROOT,"%d,%s,%.7f%n",k,draw.getIds()[i],max*model.getCanvasInfo().getPixelsPerUnit());
                }
            }
        }
    }
}
