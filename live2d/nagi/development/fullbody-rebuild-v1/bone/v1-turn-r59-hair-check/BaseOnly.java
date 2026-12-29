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
public class BaseOnly {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiV1R59.cmo3"),false);
    try(var log=new PrintWriter("base"+System.getProperty("mode","pair")+"-id.csv")){
   for(var mesh:m.getAllArtMeshes()){
    var id=mesh.getId().toString();
    boolean bangs=id.matches("RestHair_26[2-7]|(Under_Edge_|Tip_)?Hair_Bang.*|Detail51_R54_Bang.*");
    boolean longs=id.matches("RestHair_23[23]|(Under_Edge_|Tip_)?Hair_Long.*");
    boolean shorts=id.matches("RestHair_25[89]|RestHair_26[01]|(Under_Edge_|Tip_)?Hair_(Short|Temple).*|Detail51_R54_Short.*");
    boolean hide="bang59".equals(System.getProperty("mode"))?!bangs:"long59".equals(System.getProperty("mode"))?!longs:!shorts;
        if("solo".equals(System.getProperty("mode")))hide=!(bangs||id.matches("Hair_V14_Bangs.*|Under_(TempleBang|BangBridge).*|Fringe48_.*|Part40_Front.*|Detail51_R53_Bang.*"));
    if("side".equals(System.getProperty("mode")))hide=!(shorts||id.matches("Hair_V14_Short.*|Under_(ShortReverse|TurnTemple).*|Detail51_R53_ShortSide_.*"));
    if("ear".equals(System.getProperty("mode")))hide=!id.matches("(Tip_)?Hair_ShortEar_L");
 if("cheek".equals(System.getProperty("mode")))hide=!id.matches("(Tip_)?Hair_ShortSide_L");
 if("back".equals(System.getProperty("mode")))hide=!id.matches("RestHair_13[2-9]|(Under_Edge_|Tip_)?Hair_(SideBack|Back).*|Under_(Back|SideBack)_[RL]");
 if(id.startsWith("Under_")||id.startsWith("Detail51_"))hide=true;
    if(hide)for(var form:mesh.getKeyforms())form.setOpacity(0);
   }
  }
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath());
  for(int k:new int[]{0,2,33,46,95,96,97,138,144,186,192}){int t=398+k/2;
   ps.setValue(new CParameterId("ParamBoneFrame"),398+.5f*k);
   Motion.apply(398+k*.5f,(id,v)->ps.setValue(new CParameterId(id),v));var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   ImageIO.write(im.getJBufferedImage().getSubimage(378,90,780,1344),"png",new File("base"+((System.getProperty("mode","pair"))+k)+".png"));
   if(t%50==0)System.out.println("PASS "+t);
  }
  System.out.println("PASS end");
 }
}
