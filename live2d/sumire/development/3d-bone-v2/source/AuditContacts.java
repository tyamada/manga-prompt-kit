import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class AuditContacts {
    static final String[] FEET={"LoaferR","LoaferL"};
    static int index(String[] ids,String name) {
        int found=Arrays.asList(ids).indexOf(name);
        if(found<0)throw new IllegalArgumentException(name);
        return found;
    }
    public static void main(String[] args)throws Exception {
        Path work=Path.of(args[0]),runtime=work.resolve("runtime");
        var curves=RenderSumireCore.readCurves(runtime.resolve("full-body-acceptance.motion3.json"));
        try(var moc=CubismMoc.instantiate(Files.readAllBytes(runtime.resolve("sumire-3d-bone-v2.moc3")));
            var model=moc.instantiateModel()) {
            var d=model.getDrawables();
            var p=model.getParameters();
            var canvas=model.getCanvasInfo();
            var headPairs=new ArrayList<int[]>();
            for(int i=0;i<d.getCount();i++) {
                String id=d.getIds()[i];
                if(id.startsWith("HairShell"))headPairs.add(new int[]{i,index(d.getIds(),id.substring("HairShell".length()))});
            }
            var initial=new ArrayList<float[]>();
            model.update();
            for(String id:FEET)initial.add(d.getVertexPositions()[index(d.getIds(),id)].clone());
            float max=0,minHead=1;
            int samples=0,doubleHeads=0,doubleHeadsAt24fps=0;
            int entryFrames=0,riseFrames=0;
            for(int frame=0;frame<=2040;frame++) {
                float t=frame/240f;
                for(var curve:curves)
                    p.getValues()[index(p.getIds(),curve.id())]=(float)curve.value(t);
                model.update();
                for(var pair:headPairs)
                    if(Math.abs(d.getOpacities()[pair[0]]-d.getOpacities()[pair[1]])>1e-6f)
                        throw new IllegalStateException("Face/hair opacity keys differ");
                for(int foot=0;foot<FEET.length;foot++) {
                    var vertices=d.getVertexPositions()[index(d.getIds(),FEET[foot])];
                    for(int i=0;i<vertices.length;i++)max=Math.max(max,Math.abs(vertices[i]-initial.get(foot)[i]));
                }
                float opacity=0;int count=0;
                for(int i=0;i<d.getCount();i++)if(d.getIds()[i].startsWith("Head")) {
                    float o=d.getOpacities()[i];opacity=Math.max(opacity,o);if(o>.001f)count++;
                }
                if(count>1) {
                    doubleHeads++;
                    if(frame%10==0)doubleHeadsAt24fps++;
                }
                if(frame%10==0) {
                    for(int i=0;i<d.getCount();i++) {
                        String id=d.getIds()[i];
                        if(d.getOpacities()[i]<.999f)continue;
                        if(id.matches("HeadMid0[3-6]"))entryFrames++;
                        if(id.startsWith("HeadRise"))riseFrames++;
                    }
                }
                minHead=Math.min(minHead,opacity);
                samples++;
            }
            float pixels=max*canvas.getPixelsPerUnit();
            Files.writeString(work.resolve("verification/contacts-core.csv"),
                "samples,sample_hz,max_shoe_vertex_difference_px,min_max_head_opacity,head_switch_overlap_samples,head_switch_overlap_frames_24fps,entry_cel_frames,rise_cel_frames\n"
                +samples+",240,"+pixels+","+minHead+","+doubleHeads+","+doubleHeadsAt24fps+","+entryFrames+","+riseFrames+"\n");
            if(pixels>1e-4 || minHead<.998f)throw new IllegalStateException("Contact or head opacity regression "+pixels+" "+minHead);
            if(entryFrames==0 || riseFrames==0)throw new IllegalStateException("A bow phase never shows its illustration");
            System.out.printf(Locale.ROOT,"%d subframes; shoe vertices max %.8f px; head opacity %.5f%n",samples,pixels,minHead);
        }
    }
}
