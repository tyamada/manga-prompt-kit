import com.live2d.sdk.cubism.core.*;
import java.awt.image.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;

public class AuditElbowSleeve {
    static final int W=512,H=1024,N=W*H;
    static final String NAME="sumire-3d-bone-v1";
    static final String[] FIXED={"Ground","CuffR","HandRest","HandEdge","HandTurn","HandPalm"};

    static int index(CubismModel model,String name) {
        int found=Arrays.asList(model.getDrawables().getIds()).indexOf(name);
        if(found<0)throw new IllegalArgumentException(name);
        return found;
    }
    static void pose(CubismModel model,float value) {
        var params=model.getParameters();
        int index=Arrays.asList(params.getIds()).indexOf("ParamGesturePresent");
        params.getValues()[index]=value;
        model.update();
    }
    static int[] raster(CubismModel model,BufferedImage atlas,String... names) {
        int[] alpha=new int[N],part=new int[N];
        var d=model.getDrawables();
        for(String name:names) {
            int id=index(model,name);
            Arrays.fill(part,0);
            RenderSumireCore.rasterize(d,id,model.getCanvasInfo(),atlas,part);
            float opacity=d.getOpacities()[id];
            for(int i=0;i<N;i++) {
                int a=Math.round((part[i]>>>24)*opacity);
                alpha[i]=Math.max(alpha[i],a);
            }
        }
        return alpha;
    }
    static int[] hand(CubismModel model,BufferedImage atlas) {
        var d=model.getDrawables();
        var names=new ArrayList<String>();
        for(int i=0;i<d.getCount();i++)
            if(d.getIds()[i].startsWith("Hand")&&d.getOpacities()[i]>0)names.add(d.getIds()[i]);
        return raster(model,atlas,names.toArray(String[]::new));
    }
    static int overlap(int[] a,int[] b) {
        int count=0;
        for(int i=0;i<N;i++)if(a[i]>=128&&b[i]>=128)count++;
        return count;
    }
    static float fixedDifference(CubismModel old,CubismModel now) {
        float difference=0;
        for(String name:FIXED) {
            float[] a=old.getDrawables().getVertexPositions()[index(old,name)];
            float[] b=now.getDrawables().getVertexPositions()[index(now,name)];
            if(a.length!=b.length)throw new IllegalStateException("Vertex count changed for "+name);
            for(int i=0;i<a.length;i++)difference=Math.max(difference,Math.abs(a[i]-b[i]));
        }
        return difference;
    }
    static int largestDisconnectedIsland(int[] alpha) {
        var seen=new boolean[N];
        int[] queue=new int[N];
        int largest=0,runnerUp=0;
        for(int i=0;i<N;i++) {
            if(alpha[i]<128||seen[i])continue;
            int end=1;
            seen[i]=true;queue[0]=i;
            for(int n=0;n<end;n++) {
                int at=queue[n],row=at/W,col=at%W;
                for(int y=Math.max(0,row-1);y<=Math.min(H-1,row+1);y++)
                    for(int x=Math.max(0,col-1);x<=Math.min(W-1,col+1);x++) {
                        int next=y*W+x;
                        if(seen[next]||alpha[next]<128)continue;
                        seen[next]=true;queue[end++]=next;
                    }
            }
            if(end>largest){runnerUp=largest;largest=end;}
            else runnerUp=Math.max(runnerUp,end);
        }
        return runnerUp;
    }
    static int changed(int[] a,int[] b) {
        int count=0;
        for(int i=0;i<N;i++)if(a[i]!=b[i])count++;
        return count;
    }
    static void saveIsolation(CubismModel now,BufferedImage atlas,String name,Path dest) throws Exception {
        int[] argb=new int[N];
        var d=now.getDrawables();
        RenderSumireCore.rasterize(d,index(now,name),now.getCanvasInfo(),atlas,argb);
        var frame=new BufferedImage(W,H,BufferedImage.TYPE_INT_ARGB);
        frame.setRGB(0,0,W,H,argb,0,W);
        ImageIO.write(frame,"png",dest.toFile());
    }
    static void mainWork(Path before,Path after,Path out,Path scratch)throws Exception {
        try(var bm=CubismMoc.instantiate(Files.readAllBytes(before.resolve(NAME+".moc3")));
            var am=CubismMoc.instantiate(Files.readAllBytes(after.resolve(NAME+".moc3")));
            var b=bm.instantiateModel();var a=am.instantiateModel()) {
            var oldTexture=ImageIO.read(before.resolve("texture_0.png").toFile());
            var newTexture=ImageIO.read(after.resolve("texture_0.png").toFile());
            var curves=RenderSumireCore.readCurves(after.resolve("palm-prototype.motion3.json"));
            var summary=new ArrayList<String>();
            summary.add("frame,seconds,input,old_sleeve_cuff_overlap,new_sleeve_cuff_overlap,old_hand_cuff_overlap,new_hand_cuff_overlap,hand_alpha_diff,old_disconnected_sleeve_island,new_disconnected_sleeve_island");
            var newAux=Files.createDirectories(scratch.resolve("isolation"));
            for(int frame=0;frame<=108;frame++) {
                float p=(float)curves.get(0).value(frame/24.0);
                pose(b,p);pose(a,p);
                var oldSleeve=raster(b,oldTexture,"UpperSleeveR","ForeSleeveR");
                var newSleeve=raster(a,newTexture,"SleeveR");
                var oldCuff=raster(b,oldTexture,"CuffR");
                var newCuff=raster(a,newTexture,"CuffR");
                var oldHand=hand(b,oldTexture);
                var newHand=hand(a,newTexture);
                summary.add(String.format(Locale.ROOT,"%d,%.6f,%.7f,%d,%d,%d,%d,%d,%d,%d",frame,frame/24.0,p,
                    overlap(oldSleeve,oldCuff),overlap(newSleeve,newCuff),overlap(oldHand,oldCuff),overlap(newHand,newCuff),
                    changed(oldHand,newHand),largestDisconnectedIsland(oldSleeve),largestDisconnectedIsland(newSleeve)));
                if(frame==54) {
                    saveIsolation(a,newTexture,"SleeveR",newAux.resolve("peak-sleeve.png"));
                    saveIsolation(a,newTexture,"ChestCloth",newAux.resolve("peak-chest.png"));
                    saveIsolation(a,newTexture,"CuffR",newAux.resolve("peak-cuff.png"));
                }
            }
            float max=0;
            for(int i=0;i<=1000;i++) {
                float p=i/1000f;pose(b,p);pose(a,p);
                max=Math.max(max,fixedDifference(b,a));
            }
            if(max>1e-6f)throw new IllegalStateException("Hand, cuff or lower-body vertices changed: "+max);
            Files.writeString(out.resolve("elbow-continuity-frames.csv"),String.join("\n",summary)+"\n");
            Files.writeString(out.resolve("elbow-retained-geometry.csv"),
                "samples,max_fixed_drawable_vertex_delta\n1001,"+max+"\n");
            System.out.println("1001 fixed-geometry samples; max delta "+max);
        }
    }
    public static void main(String[] args)throws Exception{
        mainWork(Path.of(args[0]),Path.of(args[1]),Path.of(args[2]),Path.of(args[3]));
    }
}
