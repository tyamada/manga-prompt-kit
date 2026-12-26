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
public class Stages {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("../../../bone/v1-auto/NagiBoneAutoV1.cmo3"),false);
  m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().setDefaultValue(0);var frames=new float[]{0,52,52.5f,53,54,61,130,235,242,352,462,470,517,518,518.5f,519,535};
  for(int stage=2;stage>=0;stage--){
   if(stage==1){
    var orig=m.createModelInstance(RenderType.NORMAL);
    for(var mesh:orig.getAllArtMeshes()){
     var src=mesh.getSource();
     var p=mesh.getInterpolatedForm().getPositions().clone();
     for(var k:src.getKeyforms())k.setPositions(p.clone());
    }
    orig.dispose();m.setup();
   }
   if(stage==0){
    var orig=m.createModelInstance(RenderType.NORMAL);for(var def:orig.getAllDeformers())if(def instanceof com.live2d.cubism.doc.model.deformer.warp.CWarpDeformer w){
     var p=w.getInterpolatedForm().getPositions().clone();
     for(var k:w.getSource().getKeyforms())k.setPositions(p.clone());
    }
    orig.dispose();m.setup();
   }
   var model=m.createModelInstance(RenderType.NORMAL);
   var ps=model.getParameterSet();
   for(float t:frames){
    ps.setValue(new CParameterId("ParamBoneFrame"),t);
    var im=m.getRenderedImage(512,1024,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
    ImageIO.write(im.getJBufferedImage(),"png",new File("stage"+stage+"_"+(int)(2*t)+".png"));
   }
   model.dispose();
   System.out.println("PASS "+stage);
  }
 }
}
