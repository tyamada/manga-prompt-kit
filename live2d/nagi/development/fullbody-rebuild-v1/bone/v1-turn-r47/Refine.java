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

public class Refine extends Audit {
static void bind(CModelSource m,Object grid,CParameterGuid guid,List<CFormGuid> ids,int t)throws Exception{
 float[] keys=new float[5];for(int i=0;i<5;i++)keys[i]=397+t+.5f*i;
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);}
 static File dir;


 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+137)/.75);}
  static void build()throws Exception{
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r44/NagiBoneAutoV1.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 int x=Skin45.X,y=Skin45.Y,w=Skin45.w,h=Skin45.h,nx=36,ny=3,order=650;
 try(var out=new PrintWriter(new File(dir,"edges.csv"))){
 out.println("frame,id,activePixels");
 Curve47.init(dir);for(int t=1;t<=95;t++){
 String name="Contour45_"+t;
 var img=Curve47.layer(t,dir);int active=0;
 for(int u=0;u<w;u++)for(int v=0;v<h;v++)if((img.getRGB(u,v)>>>24)>0)active++;
 out.println(t+","+name+","+active);
 var d=new CArtMeshSource(m);d.setId(new CDrawableId(name));d.setLocalName(name);d.setCulling(false);

 float[] xy=new float[(nx+1)*(ny+1)*2],uv=xy.clone(),pos=xy.clone();int[] tri=new int[nx*ny*6];int z=0;
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 int ix=b*(nx+1)+a,j=ix*2;uv[j]=a/(float)nx;uv[j+1]=(Curve47.ys[b]-y)/(float)h;
 xy[j]=pos[j]=cx(x+w*uv[j]);xy[j+1]=pos[j+1]=cy(y+h*uv[j+1]);

 if(a<nx&&b<ny)for(int corner:new int[]{0,1,nx+2,0,nx+2,nx+1})tri[z++]=ix+corner;}
 var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),tri,CoordType.Companion.c());
 d.setPositions(xy.clone());d.setIndices(tri);d.setUvs(uv.clone());var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
 edit.setEditableMesh(ed);d.addExtension(edit,-1);
 var image=CModelImage.Companion.a(m,name,new CImageResource(img,false),name,new CModelImageGuid(UUID.randomUUID()));
 var ext=new CTextureInputExtension(d);d.addExtension(ext,-1);var input=new CTextureInput_ModelImage(ext,image);
 var mat=new CAffine();mat.translate(cx(x),cy(y));mat.scale(1/.75,1/.75);input.setOptionalTransformOnCanvas(mat);
 ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();


 var ids=new ArrayList<CFormGuid>();
 for(int i=0;i<5;i++){
 float[] shape=xy.clone();
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++)shape[2*(b*(nx+1)+a)+1]+=Curve47.move(t,i,x+a*w/nx,Curve47.ys[b])/.75;
  float opacity=new float[]{0,.54f,1,.90f,0}[i];
 var f=new CArtMeshForm(d,order+t,opacity,shape,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 bind(m,d.getKeyformGridSource(),guid,ids,t);m.getRootPart().addChild(d,-1);
 }}
 m.setup();if(!m.saveModel(new File(dir,"NagiBoneV1R47.cmo3"),false))throw new IOException();
 }

 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
