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
public class Pack {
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
  var m=CModelSource.Companion.a(file("NagiV1R51.cmo3"),false);
  var tm=m.getTextureManager();for(int page=0;page<2;page++){var atlas=new CTextureAtlas(m,"Nagi"+page,4096,4096);tm.addTextureAtlas(atlas,-1);
  int x=6,y=6,row=0;
  var tex=new BufferedImage(4096,4096,2);var g=tex.createGraphics();g.setComposite(java.awt.AlphaComposite.Src);
  var model=m.createModelInstance(RenderType.NORMAL);
  var parts=new ArrayList<>(model.getAllArtMeshes());
  parts.sort(Comparator.comparingInt(a->-a.getSource().getTextureInputExtension().getModelImageInput().getModelImage().getHeight()));
  for(var part:parts){
   if(part.getId().toString().startsWith("Detail51_")!=(page==1))continue;var d=part.getSource();var ext=d.getTextureInputExtension();var input=ext.getModelImageInput();var im=input.getModelImage();
   if(x+im.getWidth()+6>4096){y+=row+7;x=6;row=0;}
   if(y+im.getHeight()>4090)throw new IOException();
   var mat=new CAffine();mat.translate(x,y);
   var entry=new CTextureAtlas.ModelImageEntry(atlas,im.getGuid(),new CAffine());
   atlas.getModelImages().add(entry);entry.setupWithModelImageLocalToAtlasTransform(mat);
   var region=new CTextureInput_TextureAtlasRegion(ext,atlas);
   var tr=new CAffine(input.getOptionalTransformOnCanvas());tr.translate(-x,-y);
   region.setAtlasLocalToCanvasTransform(tr);ext.addTextureInput(region);ext.setCurrentTextureInputData(region);ext.updateArtMeshSourceUvs();
   g.drawImage(im.getFilteredImage().getImage().getJBufferedImage(),x,y,null);
   x+=im.getWidth()+7;row=Math.max(row,im.getHeight());
  }
  g.dispose();atlas.setCachedAtlasImage(new CImageResource(tex,false));atlas.setLockCachedAtlasImage(true);
  ImageIO.write(tex,"png",file(page==0?"viewer/atlas.png":"viewer/detail.png"));
  System.out.println("PASS atlas "+y);}tm.changeModelTextureInput_toAtlas();
  try(var out=new PrintWriter(file("texture-check.csv"))){
   out.println("mesh,page,vertices,maxErrorTexels");
   var core=Probe.load(root.toPath());
   for(var d:m.getAllArtMeshes()){
    String id=d.getId().toString();var view=core.findDrawableView(id);
    var source=d.getUvs();var exported=view.getVertexUvs();
    if(view.getTextureIndex()!=(id.startsWith("Detail51_")?1:0)||source.length!=exported.length)throw new AssertionError(id);
    double diff=0;
    for(int i=0;i<source.length;i++)diff=Math.max(diff,4096*Math.abs((i%2==0?source[i]:1-source[i])-exported[i]));
    out.println(id+","+view.getTextureIndex()+","+view.getVertexCount()+","+diff);
   }}
 }
}
