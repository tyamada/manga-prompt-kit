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
class Make55 extends Audit {
 static File root;static CModelSource m;static CPartSource face;
 static PrintWriter split;
 static BufferedImage img(CArtMeshSource a){return a.getTextureInputExtension().getModelImageInput().getModelImage().getFilteredImage().getImage().getJBufferedImage();}
 static void put(CArtMeshSource a,BufferedImage im,CAffine mat){
 var id=a.getId().toString()+"_55";var image=CModelImage.Companion.a(m,id,new CImageResource(im,false),id,new CModelImageGuid(UUID.randomUUID()));
 var ext=a.getTextureInputExtension();
 if(mat==null){var old=ext.getModelImageInput();mat=new CAffine(old.getOptionalTransformOnCanvas());ext.removeTextureInput(old);}
 var input=new CTextureInput_ModelImage(ext,image);input.setOptionalTransformOnCanvas(mat);ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 }
 static boolean same(CArtMeshForm a,CArtMeshForm b){return a.getOpacity()==b.getOpacity()&&a.getDrawOrder()==b.getDrawOrder()&&Arrays.equals(a.getPositions(),b.getPositions());}
 static void bind(CArtMeshSource d,CArtMeshSource source,boolean trim)throws Exception{
 var g=source.getKeyformGridSource().getKeyformBindings().get(0);
 var src=new ArrayList<>(source.getKeyforms());var times=new ArrayList<>(g.getKeys());
 if(times.size()!=src.size())throw new Error(source.getId().toString());
 var ids=new ArrayList<CFormGuid>();var ks=new ArrayList<Float>();
 if(trim)d.getKeyforms().clear();
 for(int i=0;i<src.size();i++){
 var f=src.get(i);if(trim&&i>0&&i+1<src.size()&&same(f,src.get(i-1))&&same(f,src.get(i+1)))continue;
 var q=trim?f:new CArtMeshForm(d,f.getDrawOrder(),f.getOpacity(),f.getPositions().clone(),CoordType.Companion.b());
 if(!trim)q.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(q);q.setup(m,d);ids.add(q.getGuid());ks.add(times.get(i));}
 float[] keys=new float[ks.size()];for(int i=0;i<keys.length;i++)keys[i]=ks.get(i);
 var grid=d.getKeyformGridSource();grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(g.getParameterGuid(),keys)),ids);
 }
 static void separate(CArtMeshSource a)throws Exception{
 var src=img(a);int w=src.getWidth(),h=src.getHeight(),count=0;
 var strand=new BufferedImage(w,h,2);var under=new BufferedImage(w,h,2);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
 int c=src.getRGB(x,y);if((c>>>24)==0)continue;
 int r=c>>16&255,g=c>>8&255,b=c&255;
 // Preserve the mixed contour at the four former light gaps in a single layer.
 String label=a.getId().toString();
 boolean protect=(label.matches("Detail51_R53_ShortSide_R_(59|62)")&&Math.hypot(x-49,y-50)<6)
 ||(label.matches("Detail51_R53_ShortSide_L_(64|67)")&&Math.hypot(x-94,y-15)<6)
 ||(label.matches("Detail51_R53_ShortSide_L_(67|70)")&&Math.hypot(x-87,y-25)<8);
 if(!protect&&b>r+5&&r<162&&g<166)strand.setRGB(x,y,c);else{under.setRGB(x,y,c);count++;}
 }
 if(count==0)return;
 String name="Skin55_"+a.getId();
 var d=new CArtMeshSource(m);d.setId(new CDrawableId(name));d.setLocalName(name);d.setCulling(false);
 var xy=a.getPositions().clone();var tri=a.getIndices().clone();
 var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),tri,CoordType.Companion.c());
 d.setPositions(xy);d.setIndices(tri);d.setUvs(a.getUvs().clone());var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
 edit.setEditableMesh(ed);d.addExtension(edit,-1);var ext=new CTextureInputExtension(d);d.addExtension(ext,-1);
 put(d,under,new CAffine(a.getTextureInputExtension().getModelImageInput().getOptionalTransformOnCanvas()));
 put(a,strand,null);bind(d,a,false);d.setTargetDeformerGuid(a.getTargetDeformerGuid());face.addChild(d,-1);
 split.println(a.getId()+","+name+","+count);
 }
 static void clean(CArtMeshSource a,CArtMeshSource alt)throws Exception{
 var src=img(a);var b=img(alt);int w=src.getWidth(),h=src.getHeight(),n=w*h;
 int[] p=src.getRGB(0,0,w,h,null,0,w),q=new int[n];boolean[] used=new boolean[n];int cut=0;
 for(int j=0;j<n;j++)if((p[j]>>>24)>0&&!used[j]){
 int ct=1;q[0]=j;used[j]=true;
 for(int i=0;i<ct;i++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
 int t=q[i]+x+w*y;if(t>=0&&t<n&&Math.abs(t%w-q[i]%w)<=1&&!used[t]&&(p[t]>>>24)>0){used[t]=true;q[ct++]=t;}}
 if(ct<=8)for(int i=0;i<ct;i++){int t=q[i];if(ct<=3||(b.getRGB(t%w,t/w)>>>24)>170||(p[t]>>>24)<115){p[t]=0;cut++;}}
 }
 if(cut>0){var dst=new BufferedImage(w,h,2);dst.setRGB(0,0,w,h,p,0,w);put(a,dst,null);}
 split.println(a.getId()+",remove,"+cut);
 }
 static void build()throws Exception{
 m=CModelSource.Companion.a(new File(root,"../v1-turn-r54/NagiV1R54.cmo3"),false);
 face=m.getRootPart();
 var meshes=new LinkedHashMap<String,CArtMeshSource>();for(var a:m.getAllArtMeshes())meshes.put(a.getId().toString(),a);
 split=new PrintWriter(new File(root,"split.csv"));split.println("source,target,texels");
 for(var entry:meshes.entrySet()){
 var name=entry.getKey();var a=entry.getValue();
 if(name.startsWith("RestHair_"))bind(a,a,true);
 if(name.matches("Fringe48_.*|Detail51_R53_(ShortSide|BangLong).*|Part40_(Front|TurnLeft|TurnRight)|Under_TurnTemple_L"))separate(a);
 }
 for(String name:meshes.keySet())if(name.startsWith("Detail51_R54_Short")){
 var a=meshes.get(name);var b=meshes.get(name.replace("Short","Bang"));if(b==null)continue;
 clean(a,b);clean(b,a);
 b.setTargetDeformerGuid(a.getTargetDeformerGuid());
 }
 split.close();
 try(var o=new PrintWriter(new File(root,"smooth.csv"))){
 o.println("warp,key,maxX");
 for(var z:m.getAllDeformers())if(z instanceof CWarpDeformerSource warp){
 String id=z.getId().toString();
 boolean seam=id.startsWith("Seam54_");boolean longer=id.startsWith("W44_");
 if(!seam&&!id.matches("W4[24]_(Tip_)?Hair_(Bang|Short|Temple|Long).*"))continue;
 var forms=warp.getKeyforms();var p=forms.stream().map(f->f.getPositions().clone()).toList();
 for(int i=1;i+1<p.size();i++){
 var v=p.get(i).clone();double peak=0;
 int row=warp.getRow(),col=warp.getCol();
 for(int j=0;j<v.length;j+=2){
 double u=(j/2/(col+1))/(double)row;
 double weight=seam?1:Math.pow(Math.sin(Math.PI*u),2);
 double delta=((p.get(i-1)[j]+p.get(i+1)[j])*.5-v[j]);
 double lim=seam?.45:longer?.42:.24;
 double dx=weight*Math.max(-lim,Math.min(lim,delta*(seam?.35:.32)));
 peak=Math.max(peak,Math.abs(dx));v[j]+=dx;
 }
 if(peak>1e-6){forms.get(i).setPositions(v);o.println(id+","+i+","+peak);}
 }}}
 m.setup();m.createModelInstance(RenderType.NORMAL);System.out.println("meshes "+m.getAllArtMeshes().size());
 if(!m.saveModel(new File(System.getProperty("output",root.toString()),"NagiV1R55.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{root=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
