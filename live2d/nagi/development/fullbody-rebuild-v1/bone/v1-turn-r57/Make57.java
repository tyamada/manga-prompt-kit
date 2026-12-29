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
class Make57 extends Audit {
 static File root;static CModelSource m;static CPartSource face;
 static PrintWriter split;
 static BufferedImage img(CArtMeshSource a){return a.getTextureInputExtension().getModelImageInput().getModelImage().getFilteredImage().getImage().getJBufferedImage();}
 static void put(CArtMeshSource a,BufferedImage im,CAffine mat){
 var id=a.getId().toString()+"_57";var image=CModelImage.Companion.a(m,id,new CImageResource(im,false),id,new CModelImageGuid(UUID.randomUUID()));
 var ext=a.getTextureInputExtension();
 if(mat==null){var old=ext.getModelImageInput();mat=new CAffine(old.getOptionalTransformOnCanvas());ext.removeTextureInput(old);}
 var input=new CTextureInput_ModelImage(ext,image);input.setOptionalTransformOnCanvas(mat);ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 }
 static void build()throws Exception{
 m=CModelSource.Companion.a(new File(root,"../v1-turn-r56/NagiV1R56.cmo3"),false);
 var tex=ImageIO.read(new File(root,"../v1-turn-r56/viewer/detail.png"));
 var sites=Files.readAllLines(root.toPath().resolve("map.csv"));
 var pos=Files.readAllLines(root.toPath().resolve("../v1-turn-r56/changes.csv"));
 var log=new PrintWriter(new File(root,"changes.csv"));log.println("mesh,atlasX,atlasY,previousAlpha,newAlpha");
 for(var a:m.getAllArtMeshes()){
 String name=a.getId().toString();
 if(!name.matches("Detail51_R54_Short_L_(88|94)"))continue;
 var xy=pos.stream().filter(z->z.startsWith(name+",")).findFirst().get().split(",");
 int x=Integer.parseInt(xy[1]),y=Integer.parseInt(xy[2]);
 var im=img(a);int w=im.getWidth(),h=im.getHeight();
 int[] p=im.getRGB(0,0,w,h,null,0,w),src=p.clone();boolean[] target=new boolean[p.length];
 for(String line:sites)if(line.contains(","+name+",")){
 var r=line.split(",");int u=Integer.parseInt(r[7])-x,v=Integer.parseInt(r[8])-y;
 if(u>0&&u<w-1&&v>0&&v<h-1)target[v*w+u]=true;
 }
 for(int pass=0;pass<12;pass++){
 int[] base=p.clone();
 for(int i=w+1;i<p.length-w-1;i++)if(target[i]&&(p[i]>>>24)<235){
 int strong=0,best=999,col=0;
 for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)if((base[i+dx+w*dy]>>>24)>165)strong++;

 if(strong<1)continue;
 for(int dy=-28;dy<=28;dy++)for(int dx=-28;dx<=28;dx++){
 int j=i+dx+w*dy,l=dx*dx+dy*dy;
 if(j<0||j>=p.length||abs(i%w-j%w)>28||l>=best)continue;
 int c=src[j];if((c>>>24)>160&&(c&255)>(c>>16&255)+6){best=l;col=c;}}
 if(col==0)continue;
 int n=0;for(int j:new int[]{i-1,i+1,i-w,i+w})if(target[j]||(src[j]>>>24)>160)n++;
 int alpha=n>=3?248:n==2?221:176;
 if(name.endsWith("_88")){
 int row=y+i/w;
 int margin=min(min(abs(row-3766),abs(row-3767)),min(abs(row-3777),abs(row-3787)));
 margin=min(margin,abs(row-3783));if(margin<=2)alpha=margin==2?100:0;
 }
 if(alpha==0)continue;
 p[i]=(col&0xffffff)|(max(src[i]>>>24,alpha)<<24);
 }}
 for(int i=0;i<p.length;i++)if(src[i]!=p[i]){
 tex.setRGB(x+i%w,y+i/w,p[i]);log.println(name+","+(x+i%w)+","+(y+i/w)+","+(src[i]>>>24)+","+(p[i]>>>24));}
 var dst=new BufferedImage(w,h,2);dst.setRGB(0,0,w,h,p,0,w);put(a,dst,null);
 }
 log.close();ImageIO.write(tex,"png",new File(root,"viewer/detail.png"));
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(root,"NagiV1R57.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{root=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
