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
public class Fit {
  static File root;
 static float weight(String id){
 if(id.matches(".*(Crown|SideBack|BackWisp|BackInner|BackCore).*"))return .72f;
 if(id.matches(".*(ShortEar|Temple|BangOuter|ShortSide).*"))return .58f;
 return id.equals("ParamLockFineR")?.48f:0;
 }
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiV1R49.cmo3"),false);
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath().resolve("../v1-turn-r49"));
  var rows=Files.readAllLines(file("frames.csv").toPath());for(int k=2;k<192;k+=2){if(!rows.get(k/2+1).endsWith(",0"))continue;for(int sign:new int[]{-1,1}){int t=398+k/2;
   ps.setValue(new CParameterId("ParamBoneFrame"),398+.5f*k);
   Motion.apply(398+k*.5f,(id,v)->ps.setValue(new CParameterId(id),Math.min(1,Math.max(-1,v+sign*weight(id)))));var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   ImageIO.write(im.getJBufferedImage().getSubimage(378,137,780,933),"png",new File(("fit"+k+"_"+sign)+".png"));
   }System.out.println("PASS "+k);
  }
  System.out.println("PASS end");
 }
}
