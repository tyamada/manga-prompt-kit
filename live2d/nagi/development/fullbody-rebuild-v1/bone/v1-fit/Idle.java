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
public class Idle {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("../v1-auto/NagiBoneAutoV1.cmo3"),false);
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();
  var frames=Files.readAllLines(file("../../rigs/v1/Bone/frames.csv").toPath());
  try(var log=new PrintWriter(file("idle.csv"),"UTF-8")){
   log.println("frame,changedFromPreviousVersion,maxChannelDifference");
   for(int t=0;t<567;t++)if(frames.get(t+1).contains(",idle,")||t==566){
    ps.setValue(new CParameterId("ParamBoneFrame"),t);
    var im=m.getRenderedImage(512,1024,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE).getJBufferedImage();
    var now=ImageIO.read(new File("edit"+t+".png"));
    int diff=0,max=0;
    for(int j=0;j<1024;j++)for(int i=0;i<512;i++){
     int a=im.getRGB(i,j),b=now.getRGB(i,j);
     if(a!=b){diff++;for(int k=0;k<32;k+=8)max=Math.max(max,Math.abs((a>>k&255)-(b>>k&255)));}
    }
    log.println(t+","+diff+","+max);
   }
  }System.out.println("PASS idle");
 }
}
