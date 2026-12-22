import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class AuditArmControls {
    static int index(String[] values,String key) {
        int i=Arrays.asList(values).indexOf(key);
        if(i<0)throw new IllegalArgumentException(key);
        return i;
    }

    static float maxDelta(float[] before,float[] after,float px) {
        float max=0;
        for(int i=0;i<before.length;i++)max=Math.max(max,Math.abs(after[i]-before[i])*px);
        return max;
    }

    public static void main(String[] args)throws Exception {
        var root=Path.of(args[0]);
        try(var moc=CubismMoc.instantiate(Files.readAllBytes(root.resolve("runtime/sumire-3d-bone-v2.moc3")));
            var model=moc.instantiateModel()) {
            var drawable=model.getDrawables();
            var parameters=model.getParameters();
            float pixels=model.getCanvasInfo().getPixelsPerUnit();
            String[] controls={"ParamUpperArm","ParamForearm","ParamWrist","ParamFingerCurl"};
            int present=index(parameters.getIds(),"ParamGesturePresent");
            StringBuilder report=new StringBuilder(
                "channel,gesture,amount,upper_px,forearm_px,cuff_px,palm_px,fingertips_px,opposite_px,shoe_px\n");
            for(String side:new String[]{"R","L"}) {
                String other=side.equals("R")?"L":"R";
                int[] guides=Arrays.stream(new String[]{"Sleeve"+side,"ForearmSleeve"+side,
                    "Cuff"+side,"Hand"+side,"FingerMiddleHand"+side,"Sleeve"+other,"Loafer"+side})
                    .mapToInt(k->index(drawable.getIds(),k)).toArray();
                int[] begins={0,1,3,4};
                for(float p:new float[]{0f,.62f,1f}) {
                    Arrays.fill(parameters.getValues(),0f);
                    parameters.getValues()[present]=p;
                    model.update();
                    if(side.equals("R")) {
                        int active=index(drawable.getIds(),"HandR");
                        for(int k=0;k<drawable.getCount();k++) {
                            String n=drawable.getIds()[k];
                            if((n.equals("HandRPresent")||n.startsWith("HandRTurn"))
                                    && drawable.getOpacities()[k]>drawable.getOpacities()[active])active=k;
                        }
                        guides[3]=active;
                        guides[4]=index(drawable.getIds(),"FingerMiddle"+drawable.getIds()[active]);
                    }
                    var baseline=Arrays.stream(guides).mapToObj(k->drawable.getVertexPositions()[k].clone()).toList();
                    for(int i=0;i<controls.length;i++) {
                        String id=controls[i]+side;
                        int parameter=index(parameters.getIds(),id);
                        for(float amount:new float[]{-1f,1f}) {
                            parameters.getValues()[parameter]=amount;
                            model.update();
                            report.append(id).append(',').append(p).append(',').append(amount);
                            for(int k=0;k<guides.length;k++) {
                                float delta=maxDelta(baseline.get(k),drawable.getVertexPositions()[guides[k]],pixels);
                                boolean moves=k>=begins[i] && k<5;
                                if(moves?delta<.05f:delta>.001f)
                                    throw new IllegalStateException(id+" at "+p+" for "+drawable.getIds()[guides[k]]+" = "+delta);
                                report.append(',').append(delta);
                            }
                            report.append('\n');
                        }
                        parameters.getValues()[parameter]=0f;
                        model.update();
                    }
                }
            }
            Files.writeString(root.resolve("verification/arm-control-isolation.csv"),report.toString());
        }
    }
}
