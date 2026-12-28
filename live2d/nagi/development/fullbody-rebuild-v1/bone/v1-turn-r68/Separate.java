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
public class Separate {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("../v1-turn-r67/NagiV1R67.cmo3"),false);
    String[] probes={"Under_Profile","Under_TurnCap","Face","Detail51_EarR_.*","Detail51_R53_ShortSide_L_.*"};
  for(int i=0;i<probes.length;i++){
  var restore=new java.util.HashMap<CArtMeshForm,Float>();
  for(var mesh:m.getAllArtMeshes())if(mesh.getId().toString().matches(probes[i]))for(var form:mesh.getKeyforms()){if(restore.size()==0)System.out.println(mesh.getId()+" "+mesh.getKeyforms().size()+" "+mesh.getTargetDeformerId());restore.put(form,form.getOpacity());form.setOpacity(0);}
  m.setup();
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath());
  for(int k:new int[]{33,35,50,64,102,103,136,140,191,192}){int t=398+k/2;
   ps.setValue(new CParameterId("ParamBoneFrame"),398+.5f*k);
   Motion.apply(398+k*.5f,(id,v)->ps.setValue(new CParameterId(id),v));var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   ImageIO.write(im.getJBufferedImage().getSubimage(378,137,780,933),"png",new File("off"+(9+i)+"_"+k+".png"));
   if(t%50==0)System.out.println("PASS "+t);
  }
  restore.forEach((f,v)->f.setOpacity(v));System.out.println("PASS "+i);} System.out.println("PASS end");
 }
}
