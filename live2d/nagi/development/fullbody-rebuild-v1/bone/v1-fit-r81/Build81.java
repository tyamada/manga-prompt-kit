package fresh;
import com.live2d.sdk.cubism.core.CubismMoc;
import com.live2d.sdk.cubism.core.CubismDrawableView;
import static java.lang.Math.*;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.param.*;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.texture.modelImage.*;
import com.live2d.cubism.doc.model.extension.textureInput.*;
import com.live2d.graphics3d.type.GVector2;
import com.live2d.graphics3d.editableMesh.GEditableMesh2;
import com.live2d.graphics3d.rendering.RenderType;
import com.live2d.type.*;
import com.live2d.doc.CoordType;
import com.live2d.graphics.CImageResource;
import java.io.*;
import java.util.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.nio.file.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.deformer.*;
import kotlin.Pair;
class Build81{
 static CWarpDeformerSource add(CModelSource m,String name,ACDeformerSource parent,String param,List<float[]> data)throws Exception{
  var d=new CWarpDeformerSource(m);d.setId(new CDeformerId(name));d.setLocalName(name);
  d.setTargetDeformerGuid(parent.getGuid());d.setRow(2);d.setCol(2);
  var ids=new ArrayList<CFormGuid>();float[] keys=new float[data.size()];int k=0;
  for(var v:data){
   keys[k++]=v[0];var f=new CWarpDeformerForm();float[] xy=new float[18];double r=toRadians(v[3]);
   for(int i=0;i<9;i++){
    double x=(i%3)*.5,y=(i/3)*.5;
    xy[2*i]=(float)(x*cos(r)-y*sin(r)+v[1]);xy[2*i+1]=(float)(x*sin(r)+y*cos(r)+v[2]);
   }
   f.setPositions(xy);
   f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());
  }
  var p=m.getAllParameters().stream().filter(a->a.getId().toString().equals(param)).findFirst().get();
  var g=d.getKeyformGridSource();g.getClass().getMethod("import",CModelSource.class,List.class,List.class)
   .invoke(g,m,List.of(new Pair<>(p.getGuid(),keys)),ids);m.getRootPart().addChild(d,-1);return d;
 }
 static double bell(double x,double w){return exp(-pow(x/w,2));}
 static float[] around(float key,GVector2 a,GVector2 b,double deg){
  double r=toRadians(deg);
  return new float[]{key,(float)(b.getX()-a.getX()*cos(r)+a.getY()*sin(r)),(float)(b.getY()-a.getX()*sin(r)-a.getY()*cos(r)),(float)deg};
 }
 public static void main(String[] args){
  try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void run(Path dir)throws Exception{
  var m=CModelSource.Companion.a(dir.resolve("../v1-fit-r80/NagiV1R80.cmo3").toFile(),false);
  var frame=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get();
  float init=frame.getDefaultValue();var depth=Files.readAllLines(dir.resolve("depth.csv"));
  var groups=new TreeMap<String,List<float[]>>();var manual=new TreeMap<String,List<float[]>>();
  var targets=new TreeMap<String,ACDeformerSource>();
  var meshes=m.getAllArtMeshes().stream().filter(d->d.getId().toString().matches("((Under_)?(Edge_)?(Forearm|Cuff.*|HandBack|Wrist|Finger_.*)|Swap_(Palm|Dorsal)_.*)_R")).toList();
  for(var d:meshes){
   var id=d.getTargetDeformerId();targets.put(id.toString(),m.getAllDeformers().stream().filter(p->p.getId().equals(id)).findFirst().get());
  }
  try(var log=new PrintWriter(dir.resolve("changes.csv").toFile())){
   log.println("frame,id,parent,dxPx,dyPx,localAngle");
   for(int t=135;t<=146;t++){
    frame.setDefaultValue(t);var model=m.createModelInstance(RenderType.NORMAL);
    var z=depth.get(t-105).split(",");double roll=Double.parseDouble(z[2])/2.60,reach=Double.parseDouble(z[1])/23.5;
    for(var entry:targets.entrySet()){
     String name=entry.getKey();var def=model.getDeformer(entry.getValue().getId());
     boolean arm=name.matches("ForearmTwistR|SleeveSeamR"),cuff=name.equals("CuffR"),wrist=name.equals("SpanwristR");
     var mesh=meshes.stream().filter(d->d.getTargetDeformerId().toString().equals(name)).findFirst().get();
     var pos=mesh.getKeyforms().get(Math.max(0,mesh.getKeyformGridSource().getKeyformBindings().get(0).getKeys().indexOf((float)t))).getPositions();
     float x=0,y=0;for(int i=0;i<pos.length;i+=2){x+=pos[i];y+=pos[i+1];}
     var pivot=new GVector2(x*2/pos.length,y*2/pos.length);
     var pt=def.transformLocalToCanvas(pivot,new GVector2(),0);
     double early=bell(t-139.6,1.06),peak=bell(t-141,.65),late=bell(t-142.45,1.04),lift=bell(t-138.4,1.18);
     double dx=reach*(-2.8*early+1.45*peak-5.75*late),dy=-2.55*early-1.9*late;
     double angle=0;
     if(arm){dx=dx*.73+lift;dy=1.8*lift+peak-3*late;angle=roll*(.5*lift+.47*late);}
     if(cuff){dx*=.84;dy=1.7*lift+.6*late;angle=roll*(1.1*lift-1.4*peak-1.4*late);}
     if(wrist)dy*=.52;
     var a=def.transformCanvasToLocal(pt,new GVector2(),0);
     var b=def.transformCanvasToLocal(new GVector2((float)(pt.getX()+4*dx),(float)(pt.getY()+4*dy)),new GVector2(),0);
     if(t==141)System.out.println(name+" "+entry.getValue().getClass().getSimpleName()+" "+x*2/pos.length+" "+y*2/pos.length);var q=(t==135||t==146)?new float[]{t,0,0,0}:around(t,a,b,angle);
     groups.computeIfAbsent(name,h->new ArrayList<>()).add(q);
     if(t==141&&(wrist||cuff||name.equals("SleeveSeamR"))){
      double turn=wrist?2:4;
      manual.put(name,List.of(around(-1,a,a,-turn),new float[4],around(1,a,a,turn)));
     }
     for(var d:meshes)if(d.getTargetDeformerId().toString().equals(name))log.println(t+","+d.getId()+","+name+","+dx+","+dy+","+angle);
    }
    model.dispose();
   }
  }
  frame.setDefaultValue(init);
  for(var entry:targets.entrySet()){
   String n=entry.getKey();ACDeformerSource p=entry.getValue();
   if(manual.containsKey(n))p=add(m,"R81_Twist_"+n,p,"ParamTwistR",manual.get(n));
   groups.get(n).add(0,new float[4]);groups.get(n).add(new float[]{566,0,0,0});var d=add(m,"R81_Fit_"+n,p,"ParamBoneFrame",groups.get(n));
   for(var mesh:meshes)if(mesh.getTargetDeformerId().toString().equals(n))mesh.setTargetDeformerGuid(d.getGuid());
  }
  m.setup();m.createModelInstance(RenderType.NORMAL);
  System.out.println(targets.keySet()+" "+meshes.size());
  if(!m.saveModel(dir.resolve("NagiV1R81.cmo3").toFile(),false))throw new IOException();
 }
}
