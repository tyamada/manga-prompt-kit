package rebuild;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.deformer.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.param.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.type.*;
import java.util.*;
import java.io.*;
import kotlin.Pair;
public class NewRig {
 // One row per parameter or deformer. The grid importer takes parameter keys and form GUIDs in matching order.
 static float num(String s){return Float.parseFloat(s);}
 static void build(File dir,String name) throws Exception {
  var m=new CModelSource(name,true);
  m.setup();
  m.getCanvas().setPixelSize(2048,4096);
  Map<String,CParameterSource> params=new LinkedHashMap<>();
  Map<String,ACDeformerSource> defs=new LinkedHashMap<>();
  var rows=java.nio.file.Files.readAllLines(new File(dir,name+".tsv").toPath());
  for(String line:rows){
   String[] w=line.split("\\t");
   if(w[0].equals("P")){
    var p=new CParameterSource(new CParameterId(w[1]),w[2],num(w[3]),num(w[4]),num(w[5]),"",new CParameterGuid(UUID.randomUUID()),CParameterSource.Type.NORMAL);
    m.getParameterSourceSet().add(p,-1);
    m.getRootParameterGroup().add(p,-1);
    params.put(w[1],p);
    continue;
   }
   boolean rot=w[0].equals("R");
   ACDeformerSource d=rot?new CRotationDeformerSource(m):new CWarpDeformerSource(m);
   d.setId(new CDeformerId(w[1]));d.setLocalName(w[1]);
   if(!w[2].equals("-")) d.setTargetDeformerGuid(defs.get(w[2]).getGuid());
   if(rot){
    var r=(CRotationDeformerSource)d;
    r.setCircleRadiusOnCanvas(18);r.setHandleLengthOnCanvas(38);
   }else{
    var a=(CWarpDeformerSource)d;a.setRow(2);a.setCol(2);
   }
   List<CFormGuid> ids=new ArrayList<>();
   float[] keys=new float[w.length-4];
   for(int i=4;i<w.length;i++){
    String[] v=w[i].split(",");
    keys[i-4]=num(v[0]);
    ACForm f;
    if(rot){
     var r=new CRotationDeformerForm();
     r.setScale(1);r.setOriginX(num(v[1]));r.setOriginY(num(v[2]));r.setAngle(num(v[3]));
     ((CRotationDeformerSource)d).getKeyforms().add(r);f=r;
    }else{
     var a=new CWarpDeformerForm();float[] points=new float[18];
     for(int j=0;j<18;j++)points[j]=num(v[j+1]);
     a.setPositions(points);((CWarpDeformerSource)d).getKeyforms().add(a);f=a;
    }
    f.setGuid(new CFormGuid(UUID.randomUUID()));f.setup(m,d);ids.add(f.getGuid());
   }
   var grid=d.getKeyformGridSource();
   if(keys.length==1)grid.setInitialKeyform(ids.get(0));
   else grid.getClass().getMethod("import",CModelSource.class,List.class,List.class)
    .invoke(grid,m,List.of(new Pair<>(params.get(w[3]).getGuid(),keys)),ids);
   m.getRootPart().addChild(d,-1);
   defs.put(w[1],d);
  }
  m.setup();
  var file=new File(dir,name+".cmo3");
  if(!m.saveModel(file,false))throw new IOException(name);
  var saved=CModelSource.Companion.a(file,false);
  var model=saved.createModelInstance(com.live2d.graphics3d.rendering.RenderType.NORMAL);
  if(saved.getAllDeformers().size()!=defs.size()||saved.getAllParameters().size()!=params.size())throw new IOException("count");
  var set=model.getParameterSet();
  int count=0;
  try(var out=new PrintWriter(new File(dir,name+".readback"),"UTF-8")){
   for(String line:rows){
    String[] w=line.split("\\t");
    if(w[0].equals("P"))continue;
    var d=model.getDeformer(new CDeformerId(w[1])).getSource();
    if(!w[2].equals("-")&&!d.getTargetDeformerGuid().equals(defs.get(w[2]).getGuid()))throw new IOException(w[1]);
    out.print(String.join("\t",Arrays.copyOf(w,4)));
    var param=params.get(w[3]);
    if(d.getKeyforms().size()!=w.length-4 || d.getDefaultKeyForm()==null)throw new IOException(w[1]);
    for(int i=4;i<w.length;i++){
     float x=num(w[i].split(",")[0]);
     if(param!=null)set.setValue(param.getGuid(),x);
     var f=param==null?d.getDefaultKeyForm():d.getKeyForm(d.getKeyformGridSource().findKeyform(set).b());
     out.print("\t"+x);
     if(f instanceof CRotationDeformerForm r)out.print(","+r.getOriginX()+","+r.getOriginY()+","+r.getAngle());
     else for(float z:((CWarpDeformerForm)f).getPositions())out.print(","+z);
     count++;
    }
    if(param!=null)set.setValue(param.getGuid(),param.getDefaultValue());
    out.println();
   }
  }
  System.out.println("PASS "+name+" "+params.size()+" parameters "+defs.size()+" deformers "+count+" forms");
 }
 public static void main(String[] args){
  try{ for(int i=1;i<args.length;i++)build(new File(args[0]),args[i]);System.exit(0); }
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
}
