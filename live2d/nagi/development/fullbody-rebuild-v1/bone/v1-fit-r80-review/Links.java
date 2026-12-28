package fresh;
import com.live2d.sdk.cubism.core.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.deformer.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.graphics3d.rendering.RenderType;
import com.live2d.graphics3d.type.GVector2;
public class Links{
 public static void main(String[] args){
  try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void run(Path dir)throws Exception{
  Locale.setDefault(Locale.ROOT);
  var root=dir.resolve("../v1-fit-r80");Motion.load(root);
  var src=CModelSource.Companion.a(root.resolve("NagiV1R80.cmo3").toFile(),false);
  var pivots=new HashSet<String>();
  for(String line:Files.readAllLines(dir.resolve("../../rigs/v1/pivots.csv")))pivots.add(line.split(",")[0]);
  var pars=src.getAllParameters();var parents=new TreeMap<String,String>();
  for(var d:src.getAllDeformers())parents.put(d.getId().toString(),String.valueOf(d.getTargetDeformerId()));
  try(var log=new PrintWriter(dir.resolve("tree.csv").toFile());var pose=new PrintWriter("pose.csv");var visible=new PrintWriter("visible.csv")){
   log.println("type,id,parent,inputs");
   Map<String,String> names=new HashMap<>();
   for(var p:pars)names.put(p.getGuid().toString(),p.getId().toString());
   for(var d:src.getAllDeformers()){
    var inputs=new ArrayList<String>();for(var b:d.getKeyformGridSource().getKeyformBindings())inputs.add(names.get(b.getParameterGuid().toString()));
    log.println("deformer,"+d.getId()+","+d.getTargetDeformerId()+","+String.join("|",inputs));
   }
   for(var d:src.getAllArtMeshes()){
    var inputs=new ArrayList<String>();for(var b:d.getKeyformGridSource().getKeyformBindings())inputs.add(names.get(b.getParameterGuid().toString()));
    log.println("mesh,"+d.getId()+","+d.getTargetDeformerId()+","+String.join("|",inputs));
   }
   log.flush();
   for(int t=0;t<567;t++){
    for(var p:pars)if(p.getId().toString().equals("ParamBoneFrame"))p.setDefaultValue(t);
    Motion.apply(t,(id,v)->{for(var p:pars)if(p.getId().toString().equals(id))p.setDefaultValue(v);});
    var m=src.createModelInstance(RenderType.NORMAL);
    for(var d:m.getAllDeformers()){
     String id=d.getId().toString();if(!pivots.contains(id))continue;
     var r=(CRotationDeformer)d;var z=r.getInterpolatedForm();
     var q=d.transformLocalToCanvas(new GVector2(0,0),new GVector2(),0);
     var p=d.transformLocalToCanvas(new GVector2(40,0),new GVector2(),0);
     pose.println(t+","+id+","+z.getOriginX()+","+z.getOriginY()+","+z.getAngle()+","+z.getScale()+","+q.getX()+","+q.getY()+","+p.getX()+","+p.getY());
    }
    for(var a:m.getAllArtMeshes())if(a.getCalculatedForm().getOpacity()>=.01)visible.println(t+","+a.getId());
    m.dispose();if(t%50==0)System.out.println(t);
   }
  }
 }
}
