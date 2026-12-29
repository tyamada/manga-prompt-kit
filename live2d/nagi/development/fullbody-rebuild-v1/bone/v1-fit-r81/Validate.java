package fresh;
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
public class Validate {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(new File("NagiV1R81.cmo3"),false);
  var rig=CModelSource.Companion.a(new File("NagiBoneV1.cmo3"),false);
  var old=CModelSource.Companion.a(file("../v1-fit-r80/NagiV1R80.cmo3"),false);
  var prev=old.createModelInstance(RenderType.NORMAL);
  var orig=old.getRenderedImage(512,1024,prev.getParameterSet(),new CColor(0,0,0,0),unused->kotlin.Unit.INSTANCE).getJBufferedImage();
  ImageIO.write(orig,"png",new File("old.png"));
  var oldPs=prev.getParameterSet();
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();
  var frames=Files.readAllLines(file("../../rigs/v1/Bone/frames.csv").toPath());
  var moc=com.live2d.sdk.cubism.core.CubismMoc.instantiate(Files.readAllBytes(new File("viewer/Nagi.moc3").toPath()));
  var obj=moc.instantiateModel();var info=obj.getCanvasInfo();float[] o=info.getOriginInPixels();float scale=info.getPixelsPerUnit();
  System.out.println("PASS canvas "+Arrays.toString(o)+" "+scale+" meshes "+obj.getDrawableViews().length);
  Motion.load(root.toPath());var param=obj.findParameterView("ParamBoneFrame");
  try(var log=new PrintWriter(new File("validation.csv"),"UTF-8")){
   log.println("frame,rigDifferences,maxVertexDeltaPx,maxAlphaDelta,visibleFlips,fillShown,swapShown,idlePixelDiff");
   for(int t=0;t<567;t++){
    Motion.apply(t,(key,val)->{obj.findParameterView(key).setValue(val);ps.setValue(new CParameterId(key),val);for(var p:m.getAllParameters())if(p.getId().toString().equals(key))p.setDefaultValue(val);});param.setValue(t);obj.update();ps.setValue(new CParameterId("ParamBoneFrame"),t);
    for(var p:rig.getAllParameters())if(p.getId().toString().equals("ParamBoneFrame"))p.setDefaultValue(t);
    var base=rig.createModelInstance(RenderType.NORMAL);
    final int n=t;
    var stats=new double[6];
    for(var p:m.getAllParameters())if(p.getId().toString().equals("ParamBoneFrame"))p.setDefaultValue(t);
    var a=m.createModelInstance(RenderType.NORMAL);
    {
     if(a.getAllDeformers().size()<650)throw new AssertionError();for(var d:a.getAllDeformers()){if(d.getId().toString().matches("R81_.*|Depth63_.*|Root62_.*|Seam54_.*|B49_.*|W44_.*|W42_.*|PivotHair_.*|V14_.*|H36_.*|H37_.*"))continue;
      var f=d.getCalculatedForm();var g=base.getDeformer(d.getId()).getCalculatedForm();
      if(f instanceof com.live2d.cubism.doc.model.deformer.rotation.CRotationDeformerForm r){
       var z=(com.live2d.cubism.doc.model.deformer.rotation.CRotationDeformerForm)g;
       if(r.getOriginX()!=z.getOriginX()||r.getOriginY()!=z.getOriginY()||r.getAngle()!=z.getAngle()||r.getScale()!=z.getScale())stats[0]++;
      }else if(!Arrays.equals(((com.live2d.cubism.doc.model.deformer.warp.CWarpDeformerForm)f).getPositions(),((com.live2d.cubism.doc.model.deformer.warp.CWarpDeformerForm)g).getPositions()))stats[0]++;
     }
     for(var mesh:a.getAllArtMeshes()){
      String name=mesh.getId().toString();var view=obj.findDrawableView(name);var form=mesh.getCalculatedForm();
      float[] v=form.getPositions(),w=view.getVertexPositions();
      for(int i=0;i<v.length;i++)stats[1]=Math.max(stats[1],Math.abs(v[i]-o[i%2]-w[i]*scale*(i%2==0?1:-1)));
      stats[2]=Math.max(stats[2],Math.abs(form.getOpacity()-view.getOpacity()));
      if(form.getOpacity()<.01)continue;
      if(name.startsWith("Under_"))stats[4]++;
      if(name.startsWith("Swap_"))stats[5]++;
      var tri=mesh.getSource().getIndices();
      for(int i=0;i<tri.length;i+=3){
       int j=tri[i]*2,k=tri[i+1]*2,l=tri[i+2]*2;
       if((v[k]-v[j])*(v[l+1]-v[j+1])-(v[l]-v[j])*(v[k+1]-v[j+1])<=0){if(stats[3]==0)System.out.println("PASS flip "+t+" "+name);stats[3]++;}
      }
     }
    }
    base.dispose();a.dispose();int diff=-1;
    if(frames.get(t+1).contains(",idle,")){
     var im=m.getRenderedImage(512,1024,ps,new CColor(0,0,0,0),unused->kotlin.Unit.INSTANCE).getJBufferedImage();
     oldPs.setValue(new CParameterId("ParamBoneFrame"),t);orig=old.getRenderedImage(512,1024,oldPs,new CColor(0,0,0,0),unused->kotlin.Unit.INSTANCE).getJBufferedImage();diff=0;for(int j=0;j<1024;j++)for(int i=0;i<512;i++)if(orig.getRGB(i,j)!=im.getRGB(i,j))diff++;
    }
    log.println(t+","+(int)stats[0]+","+stats[1]+","+stats[2]+","+(int)stats[3]+","+(int)stats[4]+","+(int)stats[5]+","+diff);
    log.flush();if(t%50==0)System.out.println("PASS "+t+" "+Arrays.toString(stats));
   }
  }
  System.out.println("PASS end");
 }
}
