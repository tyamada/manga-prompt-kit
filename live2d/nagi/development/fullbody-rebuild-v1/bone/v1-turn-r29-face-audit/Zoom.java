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
public class Zoom {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("../v1-turn-r29/NagiBoneAutoV1.cmo3"),false);
  int count=0;
  for(String line:Files.readAllLines(file("../v1-turn-r29/meshes.csv").toPath())){
   String id=line.split(",")[0];
   if(id.matches("(RestHair_|Hair_|Under_Edge_Hair_|Under_(Back|SideBack|TempleBang|ShortReverse|BangBridge|LongBehindEar|SideSleeve|WispSleeve|TurnCap|EarHairline)).*")){
    var d=(CArtMeshSource)m.getArtMeshSource(new CDrawableId(id));
    for(var f:d.getKeyforms())((CArtMeshForm)f).setOpacity(0);
    count++;
   }
  }
  System.out.println("Hidden "+count);
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();
  for(var row:Files.readAllLines(file("../v1-turn-r29/frames.csv").toPath())){if(!row.endsWith(",0"))continue;int t=Integer.parseInt(row.split(",")[0]);
   ps.setValue(new CParameterId("ParamBoneFrame"),t);
   var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   ImageIO.write(im.getJBufferedImage().getSubimage(483,137,570,600),"png",new File("Bare"+t+".png"));
   if(t%50==0)System.out.println("PASS "+t);
  }
  System.out.println("PASS end");
 }
}
