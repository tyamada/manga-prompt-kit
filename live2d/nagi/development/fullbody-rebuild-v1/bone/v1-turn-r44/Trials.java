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
public class Trials {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("../v1-turn-r43/NagiBoneAutoV1.cmo3"),false);
  try(var out=new PrintWriter(file("trials.csv"))){
  out.println("test,frame,hair,slots,skin");
  var rows=Files.readAllLines(file("frames.csv").toPath());
  for(String test:new String[]{"base","10","11","edge","rotation"}){
  var undo=new ArrayList<Runnable>();
  for(var d:m.getAllArtMeshes()){
    String id=d.getId().toString();
    if(id.equals("Hair_Refine50_"+test)||test.equals("edge")&&id.equals("Edge43_81_4")){
      for(var f:d.getKeyforms()){float a=f.getOpacity();undo.add(()->f.setOpacity(a));f.setOpacity(0);}
    }
    if(test.equals("rotation")&&id.matches("Hair_Long.*_R")){
     var p=(com.live2d.cubism.doc.model.deformer.rotation.CRotationDeformerSource)m.getDeformerSource(d.getTargetDeformerGuid());
     for(int i=75;i<=87;i++){var f=p.getKeyforms().get(355+i);float x=f.getOriginX(),a=f.getAngle();double w=.5+.5*Math.cos(Math.PI*(i-81)/7.);
     undo.add(()->{f.setOriginX(x);f.setAngle(a);});f.setOriginX((float)(x+5.8*w/.75));f.setAngle((float)(a-.11*w));}
    }
  }
  m.setup();var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();
  for(int t=398;t<=494;t++){
   int i=t-398;boolean first=i>=51&&i<=56,second=i>=75&&i<=87;
   if(!((first&&(test.equals("base")||test.length()==2))||(second&&(test.equals("base")||test.length()>2))))continue;
   ps.setValue(new CParameterId("ParamBoneFrame"),t);
   var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
   var art=ImageIO.read(file("../v1-turn-r13/hair-art/"+rows.get(i+1).split(",")[2]+"-plain.png"));
   var q=Audit.sample(art,im.getJBufferedImage().getSubimage(378,137,780,933),null)[2];
   out.println(test+","+i+","+q[0]/9+","+q[6]/9+","+q[1]/9);
   if(t%50==0)System.out.println("PASS "+t);
  }
  undo.forEach(Runnable::run);out.flush();}}System.out.println("PASS end");
 }
}
