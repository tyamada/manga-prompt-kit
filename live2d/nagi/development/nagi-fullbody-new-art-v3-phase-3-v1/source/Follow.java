import com.live2d.sdk.cubism.core.*;
import java.nio.file.*;
import java.util.*;

public class Follow {
    public static void main(String[] args) throws Exception {
        try(var moc=CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
            var model=moc.instantiateModel()){
            var draw=model.getDrawables();
            var axes=Arrays.stream(args[2].split(",")).map(model::findParameterView).map(Objects::requireNonNull).toList();
            var ref=new float[draw.getCount()][];
            int sample=0;
            for(String line:Files.readAllLines(Path.of(args[1]))){
                var vals=line.split(",");
                for(int i=0;i<axes.size();i++)axes.get(i).setValue(Float.parseFloat(vals[i]));
                model.update();
                float y=Float.parseFloat(vals[1]),z=Float.parseFloat(vals[2]);
                for(int i=0;i<ref.length;i++){
                    String id=draw.getIds()[i];
                    if(!id.matches("Turn(Head|Fringe)[0-9]+|Iris[LR]|ThinkingBrow[LR]|Brow[LR]|Lip|OriginalRoundMouth|SpeechUpperLip|SpeechLowerLip|UpperLid[LR]|LowerLid[LR]|NoseProfile|Body0000"))continue;
                    if(draw.getOpacities()[i]<=0)continue;
                    var a=draw.getVertexPositions()[i];
                    if(y==0 && z==0) ref[i]=a.clone();
                    double shift=0,error=0;
                    int n=0;
                    for(int j=0;j<a.length;j+=2){
                        double dx=ref[i][j]*640,dy=512-ref[i][j+1]*640-202;
                        if(id.startsWith("Turn") && dy>-35)continue;
                        double r=Math.toRadians(z*.68),v=dy-y*.48*(1+(dy+66)*.003);
                        double px=dx*Math.cos(r)-v*Math.sin(r),py=dx*Math.sin(r)+v*Math.cos(r);
                        double x1=a[j]*640,y1=512-a[j+1]*640-202;
                        shift=Math.max(shift,Math.hypot(dx-x1,dy-y1));
                        error=Math.max(error,Math.hypot(px-x1,py-y1));n++;
                    }
                    if(n>0)System.out.printf(Locale.ROOT,"%d,%s,%.6f,%.6f%n",sample,id,shift,id.equals("Body0000")?shift:error);
                }
                sample++;
            }
        }
    }
}
