package rebuild;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.graphics3d.rendering.RenderType;
import java.io.*;
import java.nio.file.*;
import java.util.*;
public class Probe {
 public static void main(String[] args){
  try {
   var dir=Path.of(args[0]);
   for(String mode:new String[]{"Bone","Phase3"}){
    var dest=dir.resolve(mode);
    var file=dest.resolve("Nagi"+mode+"V1.cmo3").toFile();
    var drivers=new HashSet<String>();
    for(String line:Files.readAllLines(dest.resolve("parameters.csv")))
     if(line.endsWith(",pose"))drivers.add(line.split(",")[0]);
    var source=CModelSource.Companion.a(file,false);
    try(var out=new PrintWriter(Path.of(args[1],mode+".native").toFile(),"UTF-8")){
     // Temporary instance defaults sample one pose at a time. Never save this source.
     for(int t=0;t<567;t++){
      int changed=0;
      for(var p:source.getAllParameters())if(drivers.contains(p.getId().toString())){
       p.setDefaultValue(t);changed++;
      }
      if(changed!=drivers.size())throw new IllegalStateException("driver");
      var model=source.createModelInstance(RenderType.NORMAL);
      for(var def:model.getAllDeformers()){
       if(!(Math.abs(def.getCalculatedForm().getOpacity()-1)<.0001))throw new IllegalStateException("opacity "+t+" "+def.getId()+" "+def.getCalculatedForm().getOpacity());
       String id=def.getId().toString();
       if(def instanceof CRotationDeformer r && id.startsWith("J")){
        var f=r.getCalculatedForm();
        out.println(t+","+id.substring(1)+","+f.getOriginX()+","+f.getOriginY());
       }
       if(def instanceof CWarpDeformer w){
        for(float x:w.getCalculatedForm().getPositions())if(!Float.isFinite(x))throw new IllegalStateException(id);
       }
      }
      model.dispose();
      if(t%100==0)System.out.println(mode+" "+t);
     }
    }
   }
   System.exit(0);
  }catch(Throwable err){err.printStackTrace();System.exit(1);}
 }
}
