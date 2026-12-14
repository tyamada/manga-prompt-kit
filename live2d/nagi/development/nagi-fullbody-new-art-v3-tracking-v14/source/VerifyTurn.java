import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.TreeSet;

/** Check per-drawable opacity at every plate transition in the exported MOC3. */
public class VerifyTurn {
    public static void main(String[] args) throws Exception {
        var cuts=new TreeSet<Float>();
        for(int i=-480;i<=480;i++)cuts.add(i/16f);
        for(int half=-64;half<64;half++){
            float cut=half/4f+.125f;
            cuts.add(Math.nextDown(cut));
            cuts.add(cut);
            cuts.add(Math.nextUp(cut));
        }
        int count=0;
        try (var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
             var model=moc.instantiateModel()) {
            var yaw=model.findParameterView("ParamAngleX");
            var pose=model.findParameterView("ParamNagiTrackingFrame");
            var draw=model.getDrawables();
            for(float angle:cuts){
                yaw.setValue(angle);
                for(int frame=0;frame<=1;frame++){
                    pose.setValue(frame);
                    model.update();
                    int heads=0, fringes=0;
                    String headOwner="",fringeOwner="";
                    var ids=draw.getIds();
                    var opacity=draw.getOpacities();
                    for(int i=0;i<ids.length;i++){
                        String id=ids[i];
                        if(!id.startsWith("TurnHead")&&!id.startsWith("TurnFringe"))continue;
                        if(opacity[i] <= .00001)continue;
                        if(opacity[i] < .99999)
                            throw new IllegalStateException(angle+" "+id+" partial alpha "+opacity[i]);
                        if(id.startsWith("TurnHead")){
                            heads++;
                            headOwner=id.substring("TurnHead".length());
                        }else{
                            fringes++;
                            fringeOwner=id.substring("TurnFringe".length());
                        }
                    }
                    if(heads!=1-frame||fringes!=1-frame||!headOwner.equals(fringeOwner))
                        throw new IllegalStateException(angle+" frame "+frame+" plate counts "+heads+"/"+fringes);
                    count++;
                }
            }
        }
        System.out.println(count);
    }
}
