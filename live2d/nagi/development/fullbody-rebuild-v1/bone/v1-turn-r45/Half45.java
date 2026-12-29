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
public class Half45 {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiBoneAutoV1.cmo3"),false);
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();
    var result=new BufferedImage(1080,5*144,1);var g=result.createGraphics();g.setColor(new java.awt.Color(0xe3eaf2));g.fillRect(0,0,1080,720);
  int row=0;for(int i:new int[]{0,22,47,71,94}){
  for(int k=0;k<3;k++){float t=398+i+k/2f;
   ps.setValue(new CParameterId("ParamBoneFrame"),t);
   var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   var image=im.getJBufferedImage().getSubimage(378+210,137+320,360,142);
   g.drawImage(image,360*k,row*144,null);
  }row++;}
  g.dispose();ImageIO.write(result,"png",file("half.png"));
  System.out.println("PASS end");
 }}
