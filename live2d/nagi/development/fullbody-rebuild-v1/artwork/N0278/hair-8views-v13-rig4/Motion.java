package testhair;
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
public class Motion {
 static String[] dirs={"front","right45","right90","right135","back","left135","left90","left45"};
 static String[] parts={"bare","bangs","side","back"};
 static File dir;
 static CParameterSource param(CModelSource m,String name){
 var p=new CParameterSource(new CParameterId(name),name,-4,4,0,"",new CParameterGuid(UUID.randomUUID()),CParameterSource.Type.NORMAL);
 m.getParameterSourceSet().add(p,-1);m.getRootParameterGroup().add(p,-1);return p;}
 static void bind(CModelSource m,ACDeformerSource d,CParameterSource p,List<CFormGuid> ids)throws Exception{
 var grid=d.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(p.getGuid(),new float[]{-4,0,4})),ids);
 m.getRootPart().addChild(d,-1);}
 static void make(int i)throws Exception{
 String view=dirs[i];dir=new File(view);dir.mkdirs();
 var m=new CModelSource("Nagi_"+view,true);m.setup();m.getCanvas().setPixelSize(640,1024);
 var swing=param(m,"ParamSwing");var bend=param(m,"ParamTemple");
 var rot=new CRotationDeformerSource(m);rot.setId(new CDeformerId("RootPivot"));rot.setLocalName("RootPivot");rot.setCircleRadiusOnCanvas(16);rot.setHandleLengthOnCanvas(28);
 var ids=new ArrayList<CFormGuid>();
 for(int u:new int[]{-4,0,4}){
 var f=new CRotationDeformerForm();f.setScale(1);f.setOriginX(320);f.setOriginY(100);f.setAngle((float)-Math.toDegrees(Math.atan(u/240.)));
 rot.getKeyforms().add(f);f.setGuid(new CFormGuid(UUID.randomUUID()));f.setup(m,rot);ids.add(f.getGuid());}
 bind(m,rot,swing,ids);
 var warp=new CWarpDeformerSource(m);warp.setId(new CDeformerId("TempleBend"));warp.setLocalName("TempleBend");warp.setTargetDeformerGuid(rot.getGuid());
 warp.setRow(10);warp.setCol(4);ids=new ArrayList<>();
 for(int u:new int[]{-4,0,4}){
 var f=new CWarpDeformerForm();float[] pts=new float[110];int z=0;
 for(int y=0;y<=10;y++)for(int x=0;x<=4;x++){
 pts[z++]=x*80-160+u*(i==6&&u<0&&y>=3&&y<=5?.45f:1f)*new float[]{0,0,.1f,.48f,1,.76f,.30f,.12f,0,0,0}[y];pts[z++]=y*36-76;}
 f.setPositions(pts);warp.getKeyforms().add(f);f.setGuid(new CFormGuid(UUID.randomUUID()));f.setup(m,warp);ids.add(f.getGuid());}
 bind(m,warp,bend,ids);m.setup();
 var model=m.createModelInstance(RenderType.NORMAL);var def=model.getDeformer(warp.getId());
 for(int k=0;k<4;k++){
 String name=parts[k];var src=ImageIO.read(new File("../hair-8views-v13/"+(k==0?"":"layers/")+name+"/"+view+".png"));
 int x=640,y=1024,right=0,bottom=0;
 for(int a=0;a<640;a++)for(int b=0;b<1024;b++)if((src.getRGB(a,b)>>>24)>0){x=Math.min(x,a);y=Math.min(y,b);right=Math.max(right,a+1);bottom=Math.max(bottom,b+1);}
 x-=3;y-=3;int w=right-x+3,h=bottom-y+3;
 var img=new BufferedImage(w,h,2);var g=img.createGraphics();g.setComposite(java.awt.AlphaComposite.Src);g.drawImage(src,-x,-y,null);g.dispose();
 int nx=k==2?(w+7)/8:1,ny=k==2?(h+7)/8:1;
 var d=new CArtMeshSource(m);d.setId(new CDrawableId(name));d.setLocalName(name);d.setCulling(false);
 if(k==2)d.setTargetDeformerGuid(warp.getGuid());
 float[] xy=new float[(nx+1)*(ny+1)*2],uv=xy.clone(),pos=xy.clone();int[] tri=new int[nx*ny*6];int z=0;
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 int ix=b*(nx+1)+a,j=ix*2;uv[j]=a/(float)nx;uv[j+1]=b/(float)ny;
 xy[j]=pos[j]=x+w*uv[j];xy[j+1]=pos[j+1]=y+h*uv[j+1];
 if(k==2){var p=def.transformCanvasToLocal(new GVector2(xy[j],xy[j+1]),new GVector2(),0);pos[j]=p.getX();pos[j+1]=p.getY();}
 if(a<nx&&b<ny)for(int t:new int[]{0,1,nx+2,0,nx+2,nx+1})tri[z++]=ix+t;}
 var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),tri,CoordType.Companion.c());
 d.setPositions(xy.clone());d.setIndices(tri);d.setUvs(uv.clone());var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
 edit.setEditableMesh(ed);d.addExtension(edit,-1);
 var image=CModelImage.Companion.a(m,name,new CImageResource(img,false),name,new CModelImageGuid(UUID.randomUUID()));
 var ext=new CTextureInputExtension(d);d.addExtension(ext,-1);var input=new CTextureInput_ModelImage(ext,image);
 var mat=new CAffine();mat.translate(x,y);input.setOptionalTransformOnCanvas(mat);
 ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 var f=new CArtMeshForm(d,300+(k==0?0:i>=3&&i<=5?k:4-k),1,pos,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);d.getKeyformGridSource().setInitialKeyform(f.getGuid());
 m.getRootPart().addChild(d,-1);}
 model.dispose();m.setup();
 if(!m.saveModel(new File(dir,"Nagi.cmo3"),false))throw new IOException();
 Export.root=dir;Export.build();
 Files.writeString(new File(dir,"Nagi.model3.json").toPath(),"{\"Version\":3,\"FileReferences\":{\"Moc\":\"Nagi.moc3\",\"Textures\":[\"atlas.png\"]}}");
 }
 public static void main(String[] args){try{for(String a:args)make(Integer.parseInt(a));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
