import com.live2d.sdk.cubism.core.CubismMoc;
import java.nio.file.Files;
import java.nio.file.Path;

public final class VerifyExplain {
    public static void main(String[] args) throws Exception {
        var bytes = Files.readAllBytes(Path.of(args[0]));
        try(var moc = CubismMoc.instantiate(bytes); var model = moc.instantiateModel()){
            var parameter = model.findParameterView("ParamNagiExplainFrame");
            var art = model.getDrawables();
            int samples = 0;
            int maximum = 0;
            // At 60 fps the authored 30 fps stepped curve holds its preceding cel.
            for(int tick=0;tick<=168;tick++){
                int frame = tick/2;
                parameter.setValue(frame);
                model.update();
                int visible = 0;
                for(int i=0;i<art.getCount();i++){
                    String id = art.getIds()[i];
                    if(!id.startsWith("Explain") || art.getOpacities()[i]<=.001f)continue;
                    visible++;
                    if(Integer.parseInt(id.substring(7))!=frame || art.getOpacities()[i]<.999f)
                        throw new IllegalStateException("Unexpected opacity for "+id+" at tick "+tick);
                    var geometry=art.getVertexPositions()[i];
                    if(Math.abs(geometry[2]-geometry[0])<.25f)
                        throw new IllegalStateException("Collapsed geometry for "+id);
                }
                if(visible!=1)throw new IllegalStateException("There are "+visible+" active cels at tick "+tick);
                maximum=Math.max(maximum,visible);
                samples++;
            }
            System.out.printf("{\"samples_at_60_fps\":%d,\"maximum_visible_arm_cels\":%d}%n",samples,maximum);
        }
    }
}
