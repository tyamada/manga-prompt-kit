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
public class SideTest {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiV1R54.cmo3"),false);
    try(var log=new PrintWriter(System.getProperty("mode","pair")+"-id.csv")){
   for(var mesh:m.getAllArtMeshes()){
    var id=mesh.getId().toString();
    boolean hide=id.matches(".*Hair_.*|Under_(Back|EarHairline|LongBehindEar|ShortReverse|SideBack|TurnCap|TurnTemple|WispSleeve).*|RestHair.*|Part40_.*|Detail51_.*|Edge4.*|Lock3.*|Join41.*");
    if(id.contains("Hair_Bang")||id.contains("Hair_V14_Bangs")||id.startsWith("Part40_Front")||id.startsWith("Detail51_R53_Bang")||id.startsWith("Detail51_R53_Brow"))hide=false;
        if(id.matches("RestHair_26[2-7]"))hide=false;
    if("solo".equals(System.getProperty("mode"))) hide=!id.matches("RestHair_26[2-7]|.*Hair_Bang.*|Hair_V14_Bangs.*|Under_(TempleBang|BangBridge).*|Fringe48_.*|Part40_Front.*|Detail51_R5[34]_Bang.*");
        boolean side=id.matches("RestHair_25[89]|RestHair_26[01]|(Under_Edge_|Tip_)?Hair_(Short|Temple|V14_Short).*|Under_(ShortReverse|TurnTemple).*|Detail51_R53_ShortSide_.*");
    if(id.startsWith("Detail51_R54_Short"))side=true; if(id.startsWith("Detail51_R54_Bang"))hide=false;
    if("side".equals(System.getProperty("mode")))hide=!side;
    log.println(id+","+hide);
    if(hide)for(var form:mesh.getKeyforms())form.setOpacity(0);
   }
  }
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath());
  for(int k=0;k<=192;k++){int t=398+k/2;
   ps.setValue(new CParameterId("ParamBoneFrame"),398+.5f*k);
   Motion.apply(398+k*.5f,(id,v)->ps.setValue(new CParameterId(id),v));var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   ImageIO.write(im.getJBufferedImage().getSubimage(378,90,780,936),"png",new File(((System.getProperty("mode","pair"))+k)+".png"));
   if(t%50==0)System.out.println("PASS "+t);
  }
  System.out.println("PASS end");
 }
}
