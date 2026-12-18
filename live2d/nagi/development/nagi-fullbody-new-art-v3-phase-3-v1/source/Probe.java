package nagi;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.type.CDeformerGuid;

// Read a scratch copy. Never save the editor project or rewrite its textures.
public class Probe {
    static CModelSource model;
    static Map<String,CWarpDeformerSource> nodes=new HashMap<>();
    static Map<String,List<float[]>> original=new HashMap<>();
    static Map<String,CDeformerGuid> parents=new HashMap<>();
    static Map<String,Integer> widths=new HashMap<>();
    static void set(String id,int columns){
        var w=nodes.get(id);
        int base=widths.get(id),rows=w.getRow();
        if(base!=1)throw new AssertionError(id);
        w.setCol(columns);
        int n=0;
        for(var k:w.getKeyforms()){
            float[] src=original.get(id).get(n++);
            if(src.length!=4*(rows+1))throw new AssertionError(id);
            float[] a=new float[2*(columns+1)*(rows+1)];
            for(int r=0;r<=rows;r++)for(int c=0;c<=columns;c++)for(int d=0;d<2;d++){
                int i=r*4+d;
                a[2*(r*(columns+1)+c)+d]=(c==columns)?src[i+2]:src[i]+(src[i+2]-src[i])*c/columns;
            }
            k.setPositions(a);k.setUpdated();
        }
        w.setUpdatedFlag();
    }
    static void run(String name,int... widthsInOrder)throws Exception{
        String[] chain=nodes.containsKey("TurnJawSlide")?new String[]{"TurnLead","TurnDepth","TurnJawSlide"}:new String[]{"TurnLead","TurnDepth"};
        var parent=nodes.get("FaceFeatureTilt").getGuid();
        for(int i=0;i<chain.length;i++){
            var id=chain[i];var node=nodes.get(id);int count=widthsInOrder[i];
            set(id,Math.max(1,count));
            node.setTargetDeformerGuid(parent);
            if(count>0)parent=node.getGuid();
            if(i==0)for(String part:List.of("EyeR","EyeL","BrowR","BrowL","Mouth"))
                nodes.get("Place"+part).setTargetDeformerGuid(parent);
        }
        nodes.get("TurnShape").setTargetDeformerGuid(parent);
        model.updateModelInstances();
        var options=new CModelExportSettingDialogData();
        options.setup(model);
        var settings=options.toMocSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setOriginX(320);settings.setOriginY(512);settings.setPixelsPerUnit(640);
        settings.setExportInvisibleArtMesh(true);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();exporter.a(settings);
        var data=exporter.a(model,null);
        byte[] raw=new byte[data.a().size()];
        for(int i=0;i<raw.length;i++)raw[i]=data.a().get(i);
        Files.write(Path.of(name+".moc3"),raw);
        System.out.println("EXPORTED "+name+" "+raw.length);
    }
    static void test(String[] args)throws Exception{
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        model=CModelSource.Companion.a(new File(args[0]).getCanonicalFile(),false);
        for(var d:model.getDeformerSourceSet().getSources())if(d instanceof CWarpDeformerSource w){
            String id=w.getLocalName();
            nodes.put(id,w);parents.put(id,w.getTargetDeformerGuid());widths.put(id,w.getCol());
            var list=new ArrayList<float[]>();
            for(var f:w.getKeyforms())list.add(f.getPositions().clone());
            original.put(id,list);
        }
        for(String id:new TreeSet<>(nodes.keySet())){
            var w=nodes.get(id);
            String parent=nodes.keySet().stream().filter(z->nodes.get(z).getGuid().equals(parents.get(id))).findFirst().orElse("root");
            System.out.println("GRID "+id+" "+parent+" "+w.getCol()+"x"+w.getRow());
        }
        for(String id:List.of("FaceFeaturePitch","FaceFeatureTilt","TurnLead","TurnDepth","TurnJawSlide")){
            if(!nodes.containsKey(id))continue;
            var w=nodes.get(id);
            int cols=w.getCol();
            float min=Float.POSITIVE_INFINITY,max=Float.NEGATIVE_INFINITY;
            double edge=0,all=0;
            var keys=original.get(id);
            var first=keys.get(0);
            for(var key:keys)for(int i=0;i<first.length;i+=2){
                min=Math.min(min,key[i]);max=Math.max(max,key[i]);
                double d=Math.hypot(key[i]-first[i],key[i+1]-first[i+1]);
                all=Math.max(all,d);
                if((i/2)%(cols+1)==0 || (i/2)%(cols+1)==cols)edge=Math.max(edge,d);
            }
            System.out.printf(Locale.ROOT,"SPAN %s,%d,%d,%.4f,%.4f,%.4f,%.4f%n",id,cols,w.getRow(),min,max,edge,all);
        }
        for(int i=1;i<args.length;i++){
            String[] cmd=args[i].split(":");
            run(cmd[0],Arrays.stream(cmd[1].split(",")).mapToInt(Integer::parseInt).toArray());
            System.gc();
        }
    }
    public static void main(String[] args){
        try{test(args);System.exit(0);}catch(Throwable ex){ex.printStackTrace();System.exit(1);}
    }
}
