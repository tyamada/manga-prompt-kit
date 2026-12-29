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
public class Rig {
 static File dir;
 static CModelSource m;
 static List<String> seams;
 static PrintWriter log;
 static void warp(String name,List<CArtMeshSource> ds,String control)throws Exception{
 boolean tip=name.startsWith("Tip_"),front=name.startsWith("Fringe"),top=name.contains("Crown");
 var first=ds.get(0);var parent=m.getDeformerSource(first.getTargetDeformerGuid());
 boolean local=parent instanceof CWarpDeformerSource;
 double x=1e6,y=1e6,r=-1e6,b=-1e6;
 for(var d:ds)for(var f:d.getKeyforms()){
 var a=f.getPositions();for(int i=0;i<a.length;i+=2){x=min(a[i],x);y=min(a[i+1],y);r=max(r,a[i]);b=max(b,a[i+1]);}}
 double w,h;
 if(local){x=y=0;w=h=1;}else{
 x=floor(x)-1;y=floor(y)-1;w=Integer.highestOneBit((int)(r-x+1))*2;h=Integer.highestOneBit((int)(b-y+1))*2;}
 int nx=8,ny=16;
 boolean[] pin=new boolean[ny+1];
 for(var d:ds){
 var joins=new ArrayList<Integer>();
 for(String s:seams)if(s.startsWith(name.replace("Tip_","")+","))joins.add(Integer.parseInt(s.split(",")[tip?2:1]));
 for(var f:d.getKeyforms()){
 var a=f.getPositions().clone();if(!local)for(int i=0;i<a.length;i+=2){a[i]=(float)((a[i]-x)/w);a[i+1]=(float)((a[i+1]-y)/h);}
 for(int i:joins){int j=(int)(a[i*2+1]*ny);for(int l=max(0,j);l<=min(ny,j+1);l++)pin[l]=true;}
 f.setPositions(a);}}
 var warp=new CWarpDeformerSource(m);warp.setId(new CDeformerId("B49_"+name));warp.setLocalName("B49_"+name);
 warp.setTargetDeformerGuid(first.getTargetDeformerGuid());warp.setRow(ny);warp.setCol(nx);
 var ids=new ArrayList<CFormGuid>();double peak=0;
 var p=m.getAllParameters().stream().filter(z->z.getId().toString().equals(control)).findFirst().orElse(null);
 if(p==null){p=new CParameterSource(new CParameterId(control),control.substring(5),-1,1,0,"",new CParameterGuid(UUID.randomUUID()),CParameterSource.Type.NORMAL);
 m.getParameterSourceSet().add(p,-1);m.getRootParameterGroup().add(p,-1);}
 for(int key=-1;key<=1;key++){
 var form=new CWarpDeformerForm();var a=new float[2*(nx+1)*(ny+1)];
 for(int j=0;j<a.length/2;j++){
 int row=j/(nx+1);double u=(j%(nx+1))/(double)nx,v=row/(double)ny;
 double height=local?1:(b-y)/h, width=local?1:(r-x)/w;
 double z=min(1,v/height),l=min(1,u/width);
 double shape=front?pow(sin(PI*z),2):top?sin(z*PI):tip?z*z:sin(z*PI);
 double amp=local?.024:front?3:top?2:tip?4:2;
 double dx=pin[row]?0:amp*shape*(1+(l-.5)*(name.endsWith("_R")?-.38:.38));
 peak=max(peak,abs(dx));a[2*j]=(float)(x+w*u+key*dx);a[2*j+1]=(float)(y+h*v);}
 form.setPositions(a);form.setGuid(new CFormGuid(UUID.randomUUID()));warp.getKeyforms().add(form);form.setup(m,warp);ids.add(form.getGuid());}
 var grid=warp.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(p.getGuid(),new float[]{-1,0,1})),ids);
 m.getRootPart().addChild(warp,-1);
 for(var d:ds){d.setTargetDeformerGuid(warp.getGuid());log.println(d.getId()+","+warp.getId()+","+control+","+(parent==null?"root":parent.getId())+","+peak);}
 }
 public static void main(String[] args){try{
 dir=new File(args[0]);seams=Files.readAllLines(dir.toPath().resolve("../v1-turn-r44/seams.csv"));
 m=CModelSource.Companion.a(new File(dir,"../v1-turn-r48/NagiV1R48.cmo3"),false);
 try(var out=new PrintWriter(new File(dir,"rig.csv"))){log=out;log.println("mesh,warp,control,parent,peakGridLocal");
 for(String s:new String[]{"FineR","OuterL","InnerL","Center"}){
 var group=m.getAllArtMeshes().stream().filter(d->d.getId().toString().startsWith("Fringe48_"+s+"_")).toList();
 if(group.size()!=33)throw new Error();warp("Fringe"+s,group,"ParamLock"+s);}
 for(String group:new String[]{"SideBack|BackWisp","BackInner|BackCore","Crown","Short|Temple|Long|Bang"})
 for(var d:new ArrayList<>(m.getAllArtMeshes())){
 String id=d.getId().toString();if(id.matches("(Tip_)?Hair_("+group+").*"))warp(id,List.of(d),"ParamLock"+id.replace("Tip_","").replace("Hair_",""));}
 }
 m.setup();if(!m.saveModel(new File(dir,"NagiV1R49.cmo3"),false))throw new Error();
 System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
