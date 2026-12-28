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
public class Local {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiV1R49.cmo3"),false);
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath());
  try(var out=new PrintWriter(file("local.csv"))){out.println("half,key,x,count");for(int k=161;k<=171;k++){for(int j=-5;j<=4;j++){int t=398+k/2;
   ps.setValue(new CParameterId("ParamBoneFrame"),398+.5f*k);
   Motion.apply(398+k*.5f,(id,v)->ps.setValue(new CParameterId(id),v));ps.setValue(new CParameterId("ParamLockFineR"),j*.2f);var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   var a=im.getJBufferedImage().getSubimage(378,137,780,933).getRGB(0,0,780,933,null,0,780);int n=0,sum=0;
   int anchor=484-Math.min(6,k-160)*4-Math.max(0,k-166)*2;
   for(int y=222;y<242;y++)for(int x=anchor-10;x<=anchor+10;x++)if(Audit.hair(a[y*780+x])&&!Audit.hair(a[y*780+x-1])){n++;sum+=x;break;}
   out.println(k+","+(j*.2f)+","+sum/(double)n+","+n);out.flush();}}

  }
  System.out.println("PASS end");
 }
}
