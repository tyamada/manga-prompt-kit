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
class Bow78{
 static GVector2 forward(CModel model,CArtMeshSource d,float x,float y){
  return model.getDeformer(d.getTargetDeformerId()).transformLocalToCanvas(new GVector2(x,y),new GVector2(),0);
 }
 static void run(Path dir)throws Exception{
  var m=CModelSource.Companion.a(dir.resolve("NagiV1R78.cmo3").toFile(),false);
  var frame=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get();
  double[] shift=new double[567];
  for(String s:Files.readAllLines(dir.resolve("anchors-r1.csv"))){
   var r=s.split(",");if(r[4].equals("crown"))shift[Integer.parseInt(r[0])]=Double.parseDouble(r[8]);
  }
  Map<CArtMeshSource,TreeMap<Float,CArtMeshForm>> map=new LinkedHashMap<>();
  var rest=m.createModelInstance(RenderType.NORMAL);
  for(var d:m.getAllArtMeshes())if(d.getId().toString().startsWith("RestHair_")){
   var ts=d.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
   var keys=new TreeMap<Float,CArtMeshForm>();
   for(int i=0;i<ts.size();i++)keys.put(ts.get(i),d.getKeyforms().get(i));map.put(d,keys);
  }
  try(var log=new PrintWriter("bow-hair.csv")){
   log.println("frame,crownShift,layers");
   for(int t=199;t<278;t++){
    double h=shift[t];if(abs(h)<.01)continue;
    frame.setDefaultValue(t);var model=m.createModelInstance(RenderType.NORMAL);
    for(var entry:map.entrySet()){
     var d=entry.getKey();var forms=entry.getValue();var base=forms.firstEntry().getValue();
     int id=Integer.parseInt(d.getId().toString().substring(9));
     var def=model.getDeformer(d.getTargetDeformerId());
     var q=base.getPositions().clone();
     for(int j=0;j<q.length;j+=2){
      var a=forward(rest,d,q[j],q[j+1]);double x=a.getX()/4.,y=a.getY()/4.;
      double k=id>=256?1+.30*max(0,min(1,(y-88)/75.)):1-.90*max(0,min(1,(y-103)/315.));
      double dx=id<232?(256-x)*.12*(h/70)*max(0,min(1,(y-140)/250)):0;
      var u=def.transformCanvasToLocal(new GVector2((float)((x+dx)*4),(float)((y+h*k)*4)),new GVector2(),0);
      q[j]=u.getX();q[j+1]=u.getY();
     }
     var f=new CArtMeshForm(d,base.getDrawOrder(),1,q,CoordType.Companion.b());
     f.setGuid(new CFormGuid(UUID.randomUUID()));forms.put((float)t,f);
    }
    model.dispose();log.println(t+","+h+","+map.size());
   }
  }
  rest.dispose();frame.setDefaultValue(0);
  for(var entry:map.entrySet()){
   var d=entry.getKey();var grid=d.getKeyformGridSource();var g=grid.getKeyformBindings().get(0);
   var ids=new ArrayList<CFormGuid>();float[] times=new float[entry.getValue().size()];int i=0;
   d.getKeyforms().clear();
   for(var kv:entry.getValue().entrySet()){var f=kv.getValue();d.getKeyforms().add(f);f.setup(m,d);times[i++]=kv.getKey();ids.add(f.getGuid());}
   grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(g.getParameterGuid(),times)),ids);
  }
  m.setup();m.createModelInstance(RenderType.NORMAL);
  if(!m.saveModel(new File("NagiV1R78.cmo3"),false))throw new IOException();
 }
 public static void main(String[]args){try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
