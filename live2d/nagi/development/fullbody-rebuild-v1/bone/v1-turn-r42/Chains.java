package fresh;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.graphics3d.rendering.RenderType;
import java.util.*;
import java.io.*;
public class Chains{
 public static void main(String[] args){try{
 File dir=new File(args[0]);var m=CModelSource.Companion.a(new File(dir,"NagiBoneAutoV1.cmo3"),false);
 var param=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get();
 var forms=new TreeMap<String,Set<String>>();
 for(int i=0;i<97;i++){
 param.setDefaultValue(398+i);var a=m.createModelInstance(RenderType.NORMAL);
 for(var d:a.getAllDeformers()){
 var f=d.getCalculatedForm();
 String val=f instanceof CRotationDeformerForm r?r.getOriginX()+"/"+r.getOriginY()+"/"+r.getAngle()+"/"+r.getScale():Arrays.toString(((CWarpDeformerForm)f).getPositions());
 forms.computeIfAbsent(d.getId().toString(),k->new HashSet<>()).add(val);
 }}
 try(var out=new PrintWriter(new File(dir,"hair-chains.csv"))){
 out.println("mesh,forms,parentToRoot_type_id_distinctForms");
 for(var d:m.getAllArtMeshes()){
 String id=d.getId().toString();if(!id.matches(".*(Bang|Short|Temple|Crown|Part40_|Join41_|Lock39_|Edge42_).*"))continue;
 var g=d.getTargetDeformerGuid();String chain="";
 for(int k=0;k<30&&g!=null;k++){
 var t=m.getDeformerSource(g);if(t==null)break;
 chain+=(chain.isEmpty()?"":" > ")+(t instanceof CRotationDeformerSource?"R":"W")+":"+t.getId()+"("+forms.get(t.getId().toString()).size()+")";
 g=t.getTargetDeformerGuid();}
 out.println(id+","+d.getKeyforms().size()+","+chain);
 }}
 System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
