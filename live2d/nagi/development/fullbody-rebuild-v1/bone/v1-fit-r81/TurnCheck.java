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
public class TurnCheck {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);Files.writeString(file("turn.csv").toPath(),"sample,frame,changedPixels,maxChannelDelta\n");build(true);build(false);System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build(boolean old)throws Exception{
  var m=CModelSource.Companion.a(file(old?"../v1-fit-r80/NagiV1R80.cmo3":"NagiV1R81.cmo3"),false);
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath());
  for(int i=0;i<=192;i++){float t=398+i*.5f;
   ps.setValue(new CParameterId("ParamBoneFrame"),t);
   Motion.apply(t,(id,v)->ps.setValue(new CParameterId(id),v));var im=m.getRenderedImage(512,1024,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
      var f=new File("turn"+i+".png");
   if(old)ImageIO.write(im.getJBufferedImage(),"png",f);
   else{
    var a=ImageIO.read(f);var b=im.getJBufferedImage();int n=0,max=0;
    for(int y=0;y<1024;y++)for(int x=0;x<512;x++){
     int p=a.getRGB(x,y),q=b.getRGB(x,y);if(p==q)continue;
     n++;for(int h=0;h<=24;h+=8)max=Math.max(max,Math.abs(((p>>>h)&255)-((q>>>h)&255)));
    }
    Files.writeString(file("turn.csv").toPath(),i+","+(t-398)+","+n+","+max+"\n",StandardOpenOption.APPEND);
   }
   if(t%50==0)System.out.println("PASS "+t);
  }
  System.out.println("PASS end");
 }
}
