package fresh;
import java.nio.file.*;
public class Neutral{
 public static com.live2d.sdk.cubism.core.CubismModel load(Path p)throws Exception{
 var m=Probe.load(p);Motion.load(p);Motion.apply(446,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(446);m.update();return m;}
}
