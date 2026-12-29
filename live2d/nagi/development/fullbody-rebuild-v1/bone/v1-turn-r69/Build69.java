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
class Build69{
 static double cap=.06,profile=.96,cheek=-4,part=10,brow=6,strength=.33;
 static double g(double x){return exp(-x*x);}
 static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
 static void build(File dir)throws Exception{
 var path=dir.toPath().resolve("../v1-turn-r68");
 var m=CModelSource.Companion.a(path.resolve("NagiV1R68.cmo3").toFile(),false);
 Motion.load(path);
 for(var mesh:m.getAllArtMeshes())if(mesh.getId().toString().matches("Under_Profile|Under_TurnCap")){
 var forms=mesh.getKeyforms();var grid=mesh.getKeyformGridSource();
 var times=new ArrayList<Float>(grid.getKeyformBindings().get(0).getKeys());
 for(float t:new float[]{398.5f,493.5f}){
 int i=times.indexOf(t-.5f)+1;
 var lo=forms.get(i-1);var hi=forms.get(i);var f=new CArtMeshForm();
 var p=lo.getPositions().clone();for(int j=0;j<p.length;j++)p[j]=(p[j]+hi.getPositions()[j])/2;
 f.setPositions(p);f.setOpacity((lo.getOpacity()+hi.getOpacity())/2);f.setDrawOrder(mesh.getId().toString().equals("Under_Profile")&&t==493.5f?535:lo.getDrawOrder());f.setGuid(new CFormGuid(UUID.randomUUID()));
 times.add(i,t);forms.add(i,f);f.setup(m,mesh);}
 var ids=new ArrayList<CFormGuid>();for(var f:forms)ids.add(f.getGuid());
 float[] ts=new float[times.size()];for(int j=0;j<ts.length;j++)ts[j]=times.get(j);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,ts)),ids);}
 try(var log=new PrintWriter(new File(dir,"changes.csv"))){
 log.println("id,k,maxLocalDelta,alphaBefore,alphaAfter");
 for(var mesh:m.getAllArtMeshes()){
 String id=mesh.getId().toString();
 boolean line=id.startsWith("Contour45_"),bang=id.matches("(Skin55_)?(Detail51_R53_Brow_.*)")&&mesh.getTargetDeformerId()==null;
  if(!line&&!bang&&!id.matches("Under_Profile|Under_TurnCap"))continue; var forms=mesh.getKeyforms();
 if(mesh.getKeyformGridSource().getKeyformBindings().isEmpty())continue;
 var keys=mesh.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
 for(int i=0;i<keys.size();i++){
 int k=round((keys.get(i)-398)*2);if(k<=0||k>=192)continue;
 var form=forms.get(i);float alpha=form.getOpacity();var a=form.getPositions().clone();double peak=0;
 if(id.startsWith("Under_")&&(k==1||k==191)){
 var next=forms.get(i+(k==1?1:-1));
 double w=id.equals("Under_TurnCap")?cap:profile;
 form.setOpacity((float)w);
 for(int j=0;j<a.length;j++)a[j]+=(next.getPositions()[j]-a[j])*.95;}
  if(alpha>0&&(line||bang)){
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 if(k>=42&&k<=58&&line){

 double w=g((k-50)/5.)*g((x-422)/75.)*(1-ramp((y-213)/100.));
 a[j]-=part*w/.75;a[j+1]+=part*w*.6/.75;}
 if(line&&(k>=29&&k<=41||k>=58&&k<=70)){
 double env=g((k-35)/3.8)+g((k-64)/3.6);
 double w=env*g((x-280)/36.)*g((y-396)/27.);
 a[j]+=cheek*w/.75;a[j+1]-=cheek*w*.6/.75;}
 if(id.contains("R53_Brow")&&k>=101&&k<=105){
 double w=ramp((x-405)/44.)*(1-ramp((y-172)/43.));
 double dx=k==103?brow:k==104?.8:k==102?-1.25:0;
 a[j]+=dx*w/.75;}
 }
 if(id.startsWith("Detail51_R53_Brow")&&k==103)
 form.setOpacity((float)(alpha*(1-strength)));
 }
 for(int j=0;j<a.length;j++)peak=max(peak,abs(a[j]-form.getPositions()[j]));
 if(peak>0)form.setPositions(a);
 if(peak>0||alpha!=form.getOpacity())log.println(id+","+k+","+peak+","+alpha+","+form.getOpacity());
 }}}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R69.cmo3"),false))throw new IOException();}
 public static void main(String[] args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
