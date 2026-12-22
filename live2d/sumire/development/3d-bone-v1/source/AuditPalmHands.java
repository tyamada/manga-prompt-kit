import com.live2d.sdk.cubism.core.*;
import java.awt.image.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;

public class AuditPalmHands {
    static final int WIDTH=512,HEIGHT=1024;
    static final String NAME="sumire-3d-bone-v1";
    static final String[] FIXED={"Ground","UpperSleeveR","ForeSleeveR","CuffR",
        "HandRest","HandEdge","HandTurn","HandPalm"};
    static final float OPAQUE=.999f;

    static int index(CubismModel model,String name){
        int index=Arrays.asList(model.getDrawables().getIds()).indexOf(name);
        if(index<0)throw new IllegalArgumentException(name);
        return index;
    }
    static void pose(CubismModel model,float v){
        var p=model.getParameters();
        int index=Arrays.asList(p.getIds()).indexOf("ParamGesturePresent");
        p.getValues()[index]=v;
        model.update();
    }
    static float maxHandOpacity(CubismModel model){
        var d=model.getDrawables();
        float best=0;
        for(int i=0;i<d.getCount();i++)if(d.getIds()[i].startsWith("Hand"))
            best=Math.max(best,d.getOpacities()[i]);
        return best;
    }
    static float compareFixed(CubismModel before,CubismModel after){
        float diff=0;
        for(String name:FIXED){
            float[] a=before.getDrawables().getVertexPositions()[index(before,name)];
            float[] b=after.getDrawables().getVertexPositions()[index(after,name)];
            if(a.length!=b.length)throw new IllegalArgumentException("Geometry count changed for "+name);
            for(int i=0;i<a.length;i++)diff=Math.max(diff,Math.abs(a[i]-b[i]));
        }
        return diff;
    }
    record Mask(int opaque,int mid,int low,int cuffOverlap,int area,String pixels){}
    static Mask mask(CubismModel model,BufferedImage atlas,Path out,int frame)throws Exception{
        var d=model.getDrawables();
        var c=model.getCanvasInfo();
        int[] mask=new int[WIDTH*HEIGHT],part=new int[mask.length],cuff=new int[mask.length];
        int[] order=model.getRenderOrders();
        var visible=new ArrayList<Integer>();
        for(int i=0;i<d.getCount();i++)if(d.getIds()[i].startsWith("Hand")&&d.getOpacities()[i]>0)visible.add(i);
        visible.sort(Comparator.comparingInt(i->order[i]));
        for(int i:visible){
            Arrays.fill(part,0);
            RenderSumireCore.rasterize(d,i,c,atlas,part);
            float opacity=d.getOpacities()[i];
            for(int k=0;k<part.length;k++){
                int a=Math.round((part[k]>>>24)*opacity);
                mask[k]=a+(mask[k]*(255-a)+127)/255;
            }
        }
        RenderSumireCore.rasterize(d,index(model,"CuffR"),c,atlas,cuff);
        int opaque=0,mid=0,low=0,overlap=0;
        var im=new BufferedImage(WIDTH,HEIGHT,BufferedImage.TYPE_BYTE_GRAY);
        var gray=((DataBufferByte)im.getRaster().getDataBuffer()).getData();
        for(int i=0;i<mask.length;i++){
            int a=mask[i];
            gray[i]=(byte)a;
            if(a>=240)opaque++;
            else if(a>=64)mid++;
            else if(a>=8)low++;
            if(a>=128 && (cuff[i]>>>24)>=128)overlap++;
        }
        if(out!=null) ImageIO.write(im,"png",out.resolve(String.format("frame-%04d.png",frame)).toFile());
        return new Mask(opaque,mid,low,overlap,opaque+mid+low,opaque+","+mid+","+low+","+overlap);
    }
    public static void main(String[] args)throws Exception{
        Path before=Path.of(args[0]),after=Path.of(args[1]),out=Path.of(args[2]),scratch=Path.of(args[3]);
        try(var bm=CubismMoc.instantiate(Files.readAllBytes(before.resolve(NAME+".moc3")));
            var am=CubismMoc.instantiate(Files.readAllBytes(after.resolve(NAME+".moc3")));
            var b=bm.instantiateModel();var a=am.instantiateModel()){
            var oldTexture=ImageIO.read(before.resolve("texture_0.png").toFile());
            var newTexture=ImageIO.read(after.resolve("texture_0.png").toFile());
            var curves=RenderSumireCore.readCurves(after.resolve("palm-prototype.motion3.json"));
            var samples=new TreeSet<Float>();
            for(int i=0;i<=1000;i++)samples.add(i/1000f);
            var visibility=Files.readAllLines(out.resolve("../source/parts/hand-visibility.csv"));
            for(String line:visibility.subList(1,visibility.size())){
                float cut=Float.parseFloat(line.split(",")[3]);
                if(cut>=1)continue;
                for(int i=-6;i<=6;i++)samples.add(cut+i*.00008f);
            }
            float diff=0,minBefore=1,minAfter=1,minAt=0; int unders=0;
            for(float v:samples){
                pose(b,v);pose(a,v);
                diff=Math.max(diff,compareFixed(b,a));
                minBefore=Math.min(minBefore,maxHandOpacity(b));
                float current=maxHandOpacity(a);
                if(current<minAfter){minAfter=current;minAt=v;}
                if(current<OPAQUE)unders++;
            }
            if(diff>1e-6f || unders>0)throw new IllegalStateException("Geometry delta "+diff
                +" or opacity below 1 near "+minAt+" in "+unders+" inputs");
            Path oldMasks=Files.createDirectories(scratch.resolve("before-alpha"));
            Path newMasks=Files.createDirectories(scratch.resolve("after-alpha"));
            var summary=new ArrayList<String>();
            summary.add("frame,seconds,input,old_opaque,old_mid,old_low,old_cuff_overlap,new_opaque,new_mid,new_low,new_cuff_overlap");
            for(int frame=0;frame<=108;frame++){
                float p=(float)curves.get(0).value(frame/24.0);
                pose(b,p);pose(a,p);
                var oldMask=mask(b,oldTexture,oldMasks,frame);
                var newMask=mask(a,newTexture,newMasks,frame);
                summary.add(String.format(Locale.ROOT,"%d,%.6f,%.7f,%s,%s",frame,frame/24.0,p,oldMask.pixels,newMask.pixels));
            }
            Files.writeString(out.resolve("palm-alpha-comparison.csv"),String.join("\n",summary)+"\n");
            Files.writeString(out.resolve("palm-input-comparison.csv"),"samples,max_fixed_drawable_vertex_delta,min_before_max_hand_opacity,min_after_max_hand_opacity\n"
                +samples.size()+","+diff+","+minBefore+","+minAfter+"\n");
            System.out.printf(Locale.ROOT,"%d inputs; fixed vertex max difference %.7f; hand opacity %.5f -> %.5f%n",
                              samples.size(),diff,minBefore,minAfter);
        }
    }
}
