import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class AuditPalm {
    static int id(String[] ids,String name) {
        int index=Arrays.asList(ids).indexOf(name);
        if(index<0)throw new IllegalArgumentException(name);
        return index;
    }

    public static void main(String[] args)throws Exception {
        Path modelPath=Path.of(args[0]);
        Path runtime=modelPath.resolve("runtime");
        var curves=RenderSumireCore.readCurves(runtime.resolve(args.length>1?args[1]:"palm-presentation.motion3.json"));
        try(var moc=CubismMoc.instantiate(Files.readAllBytes(runtime.resolve("sumire-3d-bone-v2.moc3")));
            var model=moc.instantiateModel()) {
            var draw=model.getDrawables();
            var params=model.getParameters();
            model.update();
            int open=id(draw.getIds(),"HandRPresent");
            int[] hands=Arrays.stream(draw.getIds())
                .filter(name->name.equals("HandR")||name.equals("HandRPresent")||name.startsWith("HandRTurn"))
                .mapToInt(name->id(draw.getIds(),name)).toArray();
            var digitPairs=new ArrayList<int[]>();
            for(int i=0;i<draw.getCount();i++) {
                String name=draw.getIds()[i];
                if(name.startsWith("Finger")&&name.contains("Hand"))
                    digitPairs.add(new int[]{i,id(draw.getIds(),name.substring(name.indexOf("Hand")).split("Segment")[0])});
            }
            int[] fixed=Arrays.stream(new String[]{"LoaferR","LoaferL","SleeveL","TorsoVest"})
                .mapToInt(name->id(draw.getIds(),name)).toArray();
            var rest=Arrays.stream(fixed).mapToObj(i->draw.getVertexPositions()[i].clone()).toList();
            float fixedMax=0, handMin=1;
            int both=0,both24=0,open24=0;
            for(int n=0;n<=1080;n++) {
                for(var curve:curves)
                    params.getValues()[id(params.getIds(),curve.id())]=(float)curve.value(n/240f);
                model.update();
                for(var pair:digitPairs)
                    if(Math.abs(draw.getOpacities()[pair[0]]-draw.getOpacities()[pair[1]])>1e-6f)
                        throw new IllegalStateException("Palm/fingertip opacity keys differ");
                for(int j=0;j<fixed.length;j++) {
                    var xy=draw.getVertexPositions()[fixed[j]];
                    for(int k=0;k<xy.length;k++)fixedMax=Math.max(fixedMax,Math.abs(xy[k]-rest.get(j)[k]));
                }
                float highest=0;
                int visible=0;
                for(int hand:hands) {
                    float alpha=draw.getOpacities()[hand];
                    highest=Math.max(highest,alpha);
                    if(alpha>.001f)visible++;
                }
                handMin=Math.min(handMin,highest);
                if(visible>1) {
                    both++;
                    if(n%10==0)both24++;
                }
                if(n%10==0 && draw.getOpacities()[open]>=.999f)open24++;
            }
            fixedMax*=model.getCanvasInfo().getPixelsPerUnit();
            if(fixedMax>.0001f || handMin<.998f || both24>0 || open24==0)
                throw new IllegalStateException("Position or palm visibility regression");
            String summary=args.length>2?args[2]:args.length<2?"palm-core.csv":
                args[1].equals("palm-individual-fingers.motion3.json")?"finger-articulation-core.csv":"arm-articulation-core.csv";
            Files.writeString(modelPath.resolve("verification").resolve(summary),
                "samples,sample_hz,max_fixed_drawable_delta_px,min_max_hand_opacity,overlap_samples,overlap_24fps,open_palm_frames\n"
                 +"1081,240,"+fixedMax+","+handMin+","+both+","+both24+","+open24+"\n");
        }
    }
}
