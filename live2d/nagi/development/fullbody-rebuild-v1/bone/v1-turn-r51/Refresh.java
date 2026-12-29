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
public class Refresh {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiV1R51.cmo3"),false);
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath());
  for(int k=0;k<=192;k++){if(k>12&&k<182)continue;int t=398+k/2;
   ps.setValue(new CParameterId("ParamBoneFrame"),398+.5f*k);
   Motion.apply(398+k*.5f,(id,v)->ps.setValue(new CParameterId(id),v));var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   ImageIO.write(im.getJBufferedImage().getSubimage(378,137,780,933),"png",new File((k%2==0?"ZoomHair"+t:"mid51_"+(t-398))+".png"));
   if(k%2==0){
 var small=m.getRenderedImage(512,1024,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
 ImageIO.write(small.getJBufferedImage(),"png",new File("edit"+t+".png"));}
 if(t%50==0)System.out.println("PASS "+t);
  }
  System.out.println("PASS end");
 }
}
