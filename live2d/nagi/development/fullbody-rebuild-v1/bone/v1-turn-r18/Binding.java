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
public class Binding {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiBoneAutoV1.cmo3"),false);
  var model=m.createModelInstance(RenderType.NORMAL);
  if(model.getAllArtMeshes().size()!=414||model.getAllDeformers().size()!=422)throw new IOException();
  Set<String> unique=new HashSet<>();
  for(String line:Files.readAllLines(file("pivots.csv").toPath()).subList(1,41)){
   var v=line.split(",");
   var d=model.getArtMesh(new CDrawableId(v[0])).getSource();
   var pivot=model.getDeformer(new CDeformerId(v[1])).getSource();
   var parent=model.getDeformer(new CDeformerId(v[2])).getSource();
   if(!unique.add(v[1])||!pivot.getGuid().equals(d.getTargetDeformerGuid())||!parent.getGuid().equals(pivot.getTargetDeformerGuid())||pivot.getKeyforms().size()!=Integer.parseInt(v[3]))throw new IOException(v[0]);
  }
  System.out.println("PASS "+unique.size()+" mesh -> rotation -> parent");
 }
}
