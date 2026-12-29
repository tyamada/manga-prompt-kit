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
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.cubism.doc.model.exporter.*;
public class Atlas {
 static File root;
 static File file(String path){return new File(root,path);}
 static <T> T progress()throws Exception{
  var c=Class.forName("com.live2d.util.a.a");var factory=c.getField("a").get(null);
  return (T)factory.getClass().getMethod("a").invoke(factory);
 }
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("NagiBoneV1R47.cmo3"),false);
  var tm=m.getTextureManager();var atlas=new CTextureAtlas(m,"Nagi",4096,4096);tm.addTextureAtlas(atlas,-1);
  int x=6,y=6,row=0;
  var tex=new BufferedImage(4096,4096,2);var g=tex.createGraphics();g.setComposite(java.awt.AlphaComposite.Src);
  var model=m.createModelInstance(RenderType.NORMAL);
  var parts=new ArrayList<>(model.getAllArtMeshes());
  parts.sort(Comparator.comparingInt(a->-a.getSource().getTextureInputExtension().getModelImageInput().getModelImage().getHeight()));
  for(var part:parts){
   var d=part.getSource();var ext=d.getTextureInputExtension();var input=ext.getModelImageInput();var im=input.getModelImage();
   if(x+im.getWidth()+6>4096){y+=row+12;x=6;row=0;}
   if(y+im.getHeight()>4090)throw new IOException();
   var mat=new CAffine();mat.translate(x,y);
   var entry=new CTextureAtlas.ModelImageEntry(atlas,im.getGuid(),new CAffine());
   atlas.getModelImages().add(entry);entry.setupWithModelImageLocalToAtlasTransform(mat);
   var region=new CTextureInput_TextureAtlasRegion(ext,atlas);
   var tr=new CAffine(input.getOptionalTransformOnCanvas());tr.translate(-x,-y);
   region.setAtlasLocalToCanvasTransform(tr);ext.addTextureInput(region);ext.setCurrentTextureInputData(region);ext.updateArtMeshSourceUvs();
   g.drawImage(im.getFilteredImage().getImage().getJBufferedImage(),x,y,null);
   x+=im.getWidth()+12;row=Math.max(row,im.getHeight());
  }
  g.dispose();atlas.setCachedAtlasImage(new CImageResource(tex,false));atlas.setLockCachedAtlasImage(true);
  tm.changeModelTextureInput_toAtlas();
  System.out.println("PASS atlas "+y);
  var moc=com.live2d.sdk.cubism.core.CubismMoc.instantiate(Files.readAllBytes(file("viewer/Nagi.moc3").toPath()));
  var instance=moc.instantiateModel();instance.update();
  double err=0;
  for(var part:parts){
   var d=part.getSource();float[] a=d.getUvs(),b=instance.findDrawableView(d.getId().toString()).getVertexUvs();
   if(a.length!=b.length)throw new AssertionError();
   for(int i=0;i<a.length;i++)err=Math.max(err,Math.abs(a[i]-(i%2==0?b[i]:1-b[i])));
  }
  System.out.println("UV error "+err);
  ImageIO.write(tex,"png",new File("final.png"));
 }
}
