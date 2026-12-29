package fresh;
import com.live2d.sdk.cubism.core.CubismMoc;
import com.live2d.sdk.cubism.core.CubismDrawableView;
import static java.lang.Math.*;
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
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.deformer.*;

import com.live2d.cubism.doc.model.parts.CPartSource;
class Make56 extends Audit {
 static File root;static CModelSource m;static CPartSource face;
 static PrintWriter split;
 static BufferedImage img(CArtMeshSource a){return a.getTextureInputExtension().getModelImageInput().getModelImage().getFilteredImage().getImage().getJBufferedImage();}
 static void put(CArtMeshSource a,BufferedImage im,CAffine mat){
 var id=a.getId().toString()+"_56";var image=CModelImage.Companion.a(m,id,new CImageResource(im,false),id,new CModelImageGuid(UUID.randomUUID()));
 var ext=a.getTextureInputExtension();
 if(mat==null){var old=ext.getModelImageInput();mat=new CAffine(old.getOptionalTransformOnCanvas());ext.removeTextureInput(old);}
 var input=new CTextureInput_ModelImage(ext,image);input.setOptionalTransformOnCanvas(mat);ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 }
 static boolean tune(String id){return id.matches("W42_(Tip_)?Hair_(BangNeedle_L|BangOuter_R|BangTemple_[LR]|ShortEar_[LR]|ShortSide_R|Temple_R)");}
 static void build()throws Exception{
 var prior=CModelSource.Companion.a(new File(root,"../v1-turn-r54/NagiV1R54.cmo3"),false);
 var data=new HashMap<String,List<float[]>>();
 for(var z:prior.getAllDeformers())if(z instanceof CWarpDeformerSource w&&tune(z.getId().toString()))data.put(z.getId().toString(),w.getKeyforms().stream().map(f->f.getPositions().clone()).toList());
 prior=null;System.gc();
 m=CModelSource.Companion.a(new File(root,"../v1-turn-r55/NagiV1R55.cmo3"),false);
 for(var z:m.getAllDeformers())if(z instanceof CWarpDeformerSource w&&tune(z.getId().toString())){
 var forms=w.getKeyforms();var ref=data.get(z.getId().toString());
 for(int i=0;i<forms.size();i++){
 var p=forms.get(i).getPositions();System.arraycopy(ref.get(i),0,p,0,p.length);}}
 var model=m.createModelInstance(RenderType.NORMAL);
 var parts=new ArrayList<>(model.getAllArtMeshes());
 parts.sort(Comparator.comparingInt(a->-a.getSource().getTextureInputExtension().getModelImageInput().getModelImage().getHeight()));
 var cuts=Files.readAllLines(root.toPath().resolve("cut.csv"));var sites=Files.readAllLines(root.toPath().resolve("map.csv"));
 var log=new PrintWriter(new File(root,"changes.csv"));log.println("id,u,v,cut,fill");
 int x=6,y=6,row=0;
 for(var part:parts){
 var a=part.getSource();var name=a.getId().toString();if(!name.startsWith("Detail51_"))continue;
 var im=img(a);int w=im.getWidth(),h=im.getHeight();
 if(x+w+6>4096){y+=row+7;x=6;row=0;}
 if(name.startsWith("Detail51_R54_")){
 int[] p=im.getRGB(0,0,w,h,null,0,w),q=new int[p.length];int remove=0,add=0;
 for(String line:cuts)if(line.startsWith(name+",")){
 var r=line.split(",");int j=Integer.parseInt(r[1])-x+w*(Integer.parseInt(r[2])-y);
 boolean[] seen=new boolean[p.length];int size=1;q[0]=j;seen[j]=true;
 for(int z=0;z<size;z++)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int i=q[z]+dy*w+dx;if(i>=0&&i<p.length&&!seen[i]&&abs(i%w-q[z]%w)<=1&&(p[i]>>>24)>0){q[size++]=i;seen[i]=true;}}
 System.out.println("cut "+line+" "+size);
 if(size==89&&name.equals("Detail51_R54_Short_L_35")){for(int at:new int[]{j,j+w-1,j+2*w-1}){p[at]=0;remove++;}}
 if(size<=14)for(int i=0;i<size;i++){if(p[q[i]]!=0)remove++;p[q[i]]=0;}
 }
 var src=p.clone();
 for(String line:sites)if(line.contains(","+name+",")){
 var r=line.split(",");int u=Integer.parseInt(r[7])-x,v=Integer.parseInt(r[8])-y;
 if(u<1||u>=w-1||v<1||v>=h-1)continue;
 int j=v*w+u,chosen=0,best=10;
 for(int dy=-3;dy<=3;dy++)for(int dx=-3;dx<=3;dx++){
 int i=j+dy*w+dx,l=dx*dx+dy*dy;
 if(i>=0&&i<p.length&&abs(i%w-u)<=3&&l<best&&(src[i]>>>24)>190&&(src[i]&255)>(src[i]>>16&255)+5){best=l;chosen=src[i];}}
 if(!name.matches("Detail51_R54_Short_L_(26|75)")&&chosen!=0&&(p[j]>>>24)<190){p[j]=(chosen&0xffffff)|0xdf000000;add++;}
 }
 if(remove+add>0){var dst=new BufferedImage(w,h,2);dst.setRGB(0,0,w,h,p,0,w);put(a,dst,null);}
 log.println(name+","+x+","+y+","+remove+","+add);}
 x+=w+7;row=Math.max(row,h);
 }
 log.close();m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(System.getProperty("output",root.toString()),"NagiV1R56.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{root=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
