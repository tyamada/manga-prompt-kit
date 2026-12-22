import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class AuditIndependentFingers {
    static int find(String[] names,String name) {
        int i=Arrays.asList(names).indexOf(name);
        if(i<0)throw new IllegalArgumentException(name);
        return i;
    }
    static float change(float[] stored,float[] actual,float pixels) {
        float delta=0;
        for(int i=0;i<stored.length;i++)delta=Math.max(delta,Math.abs(stored[i]-actual[i])*pixels);
        return delta;
    }
    public static void main(String[] args)throws Exception {
        Path root=Path.of(args[0]);
        try(var moc=CubismMoc.instantiate(Files.readAllBytes(root.resolve("runtime/sumire-3d-bone-v2.moc3")));
            var model=moc.instantiateModel()) {
            var draw=model.getDrawables();var input=model.getParameters();
            float pixels=model.getCanvasInfo().getPixelsPerUnit();
            var names=draw.getIds();
            var params=input.getIds();
            var digits=List.of("Thumb","Index","Middle","Ring","Little");
            var report=new StringBuilder("channel,present,amount,drawing,digit_delta_px,other_digit_max_px,palm_cuff_arm_and_shoe_max_px\n");
            int present=find(params,"ParamGesturePresent");
            for(String side:List.of("R","L"))for(float p:new float[]{0f,.62f,1f}) {
                Arrays.fill(input.getValues(),0);
                input.getValues()[present]=p;
                model.update();
                int active=find(names,"Hand"+side);
                if(side.equals("R"))for(int i=0;i<names.length;i++)
                    if((names[i].startsWith("HandRTurn")||names[i].equals("HandRPresent"))
                        && draw.getOpacities()[i]>draw.getOpacities()[active])active=i;
                String paint=names[active];
                List<Integer> fixed=List.of(active,find(names,"Cuff"+side),find(names,"ForearmSleeve"+side),
                    find(names,"Sleeve"+side),find(names,"LoaferR"),find(names,"LoaferL"));
                int[] controlled=digits.stream().mapToInt(d->find(names,"Finger"+d+paint)).toArray();
                var old=Arrays.stream(controlled).mapToObj(i->draw.getVertexPositions()[i].clone()).toList();
                var held=fixed.stream().map(i->draw.getVertexPositions()[i].clone()).toList();
                for(int d=0;d<digits.size();d++) {
                    String id="Param"+digits.get(d)+"Bend"+side;
                    int key=find(params,id);
                    for(float v:new float[]{-1f,1f}) {
                        input.getValues()[key]=v;model.update();
                        float own=change(old.get(d),draw.getVertexPositions()[controlled[d]],pixels);
                        float other=0,remain=0;
                        for(int j=0;j<controlled.length;j++)if(j!=d)
                            other=Math.max(other,change(old.get(j),draw.getVertexPositions()[controlled[j]],pixels));
                        for(int j=0;j<fixed.size();j++)
                            remain=Math.max(remain,change(held.get(j),draw.getVertexPositions()[fixed.get(j)],pixels));
                        if(own<.1f || other>.001f || remain>.001f)
                            throw new IllegalStateException(id+" at "+p+": "+own+"/"+other+"/"+remain);
                        report.append(id).append(',').append(p).append(',').append(v).append(',').append(paint)
                            .append(',').append(own).append(',').append(other).append(',').append(remain).append('\n');
                    }
                    input.getValues()[key]=0;model.update();
                }
            }
            Files.writeString(root.resolve("verification/finger-control-isolation.csv"),report.toString());
        }
    }
}
