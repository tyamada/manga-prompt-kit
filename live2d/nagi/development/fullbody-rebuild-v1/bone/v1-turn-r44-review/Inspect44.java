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
public class Inspect44 {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiBoneAutoV1.cmo3"),false);
 var dir=file("../v1-turn-r44-review");
 try(var out=new PrintWriter(new File(dir,"parts.csv"))){
 out.println("mesh,w,h,opaque,partial,vertices,triangles,parent,alpha0,alpha23,alpha72");
 var core=com.live2d.sdk.cubism.core.CubismMoc.instantiate(Files.readAllBytes(file("viewer/Nagi.moc3").toPath())).instantiateModel();
 for(var d:m.getAllArtMeshes()){
 String id=d.getId().toString();
 if(!id.matches("Face|Chin.*|Jaw.*|Under_.*(Face|Temple|Brow|Ear|Hair_Bang).*|(Tip_)?Hair_(Bang|Temple|Short|V14_Bang).*|Edge4.*|Lock.*|Part40.*|Join.*|Brow.*"))continue;
 var im=d.getTextureInputExtension().getModelImageInput().getModelImage().getFilteredImage().getImage().getJBufferedImage();
 int o=0,p=0;for(int y=0;y<im.getHeight();y++)for(int x=0;x<im.getWidth();x++){int a=im.getRGB(x,y)>>>24;if(a==255)o++;else if(a>0)p++;}
 var par=m.getDeformerSource(d.getTargetDeformerGuid());
 out.print(id+","+im.getWidth()+","+im.getHeight()+","+o+","+p+","+d.getPositions().length/2+","+d.getIndices().length/3+","+(par==null?"":par.getId()));
 for(int i:new int[]{0,23,72}){core.findParameterView("ParamBoneFrame").setValue(398+i);core.update();out.print(","+core.findDrawableView(id).getOpacity());}out.println();
 }}
 for(String key:new String[]{"base","hi","over","under","chin","jaw","face","bang"}){
 var undo=new ArrayList<Runnable>();
 for(var d:m.getAllArtMeshes()){
 String id=d.getId().toString();
 boolean off=switch(key){
 case "over"->id.matches("Edge4.*|Lock.*|Part40.*|Join.*|Hair_Refine.*|Hair_V14.*");
 case "under"->id.startsWith("Under_");
 case "chin"->id.equals("Chin");
 case "jaw"->id.equals("JawLine");
 case "face"->!id.equals("Face");
 case "bang"->!id.matches("(Tip_)?Hair_(Bang|Temple|Short).*");
 default->false;};
 if(off)for(var f:d.getKeyforms()){float a=f.getOpacity();undo.add(()->f.setOpacity(a));f.setOpacity(0);}
 }
 m.setup();var model=m.createModelInstance(RenderType.NORMAL);var ps=model.getParameterSet();
 int k=key.equals("hi")?2:1;
 for(int i:new int[]{0,23,72}){
 ps.setValue(new CParameterId("ParamBoneFrame"),398+i);
 var im=m.getRenderedImage(1536*k,3072*k,ps,new CColor(0,0,0,0),a->kotlin.Unit.INSTANCE);
 ImageIO.write(im.getJBufferedImage().getSubimage(378*k,137*k,780*k,500*k),"png",new File("test44"+key+i+".png"));
 }
 undo.forEach(Runnable::run);System.out.println("PASS "+key);
 }
 }}
