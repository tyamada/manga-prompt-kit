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
public class List78 {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  boolean old=!file("NagiV1R78.cmo3").exists();var m=CModelSource.Companion.a(file(old?"../v1-turn-r77/NagiV1R77.cmo3":"NagiV1R78.cmo3"),false);
  try(var log=new PrintWriter("layers.csv")){
  for(var d:m.getAllArtMeshes()){
   var grid=d.getKeyformGridSource().getKeyformBindings();if(grid.isEmpty())continue;
   var keys=grid.get(0).getKeys();if(keys.size()<120)continue;
   log.println(d.getId()+","+d.getTargetDeformerId()+","+keys.size()+","+keys.get(0)+","+keys.get(keys.size()-1));
  }}
 }
}
