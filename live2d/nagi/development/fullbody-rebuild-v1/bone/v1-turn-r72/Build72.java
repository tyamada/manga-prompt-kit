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
class Build72{
  static double g(double x){return exp(-x*x);}
 static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
 static void build(File dir)throws Exception{
 var path=dir.toPath().resolve("../v1-turn-r71");
 var m=CModelSource.Companion.a(path.resolve("NagiV1R71.cmo3").toFile(),false);
 Motion.load(path);
 var core=Probe.load(path);var center=new HashMap<Integer,double[]>();
 for(int k:new int[]{1,191}){
 float t=398+k*.5f;Motion.apply(t,(id,v)->core.findParameterView(id).setValue(v));core.findParameterView("ParamBoneFrame").setValue(t);core.update();
 var q=core.findDrawableView("Under_Profile").getVertexPositions();
 double[] w=new double[q.length];for(int j=0;j<w.length;j+=2){w[j]=390+1536*q[j];w[j+1]=1399-1536*q[j+1];}center.put(k,w);}
 try(var log=new PrintWriter(new File(dir,"changes.csv"))){
 log.println("id,k,maxLocalDelta,alphaBefore,alphaAfter");
 for(var mesh:m.getAllArtMeshes()){
 String id=mesh.getId().toString();
 boolean line=id.startsWith("Contour45_"),bang=id.matches("(Skin55_)?(Detail51_R53_Brow_.*|Part40_TurnLeft|Fringe48_FineR_.*)")&&mesh.getTargetDeformerId()==null;
  if(!line&&!bang&&!id.equals("Under_Profile"))continue; var forms=mesh.getKeyforms();
 if(mesh.getKeyformGridSource().getKeyformBindings().isEmpty())continue;
 var keys=mesh.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
 for(int i=0;i<keys.size();i++){
 int k=round((keys.get(i)-398)*2);if(k<=0||k>=192)continue;
 var form=forms.get(i);float alpha=form.getOpacity();var a=form.getPositions().clone();double peak=0;
 if(id.equals("Under_Profile")&&(k==1||k==191)){
 var w=center.get(k);
 for(int j=0;j<a.length;j+=2){
 double z=ramp((w[j+1]-300)/40.);
 if(k==191)a[j]+=z*.003;
 a[j+1]+=z*.001;
 }}
 if(alpha>0&&(line||bang)){
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 if(line&&(k>=32&&k<=38||k>=61&&k<=67)){
 double env=g((k-35)/1.85)+g((k-64)/1.85);
 double w=k<50?env*g((x-279)/27.)*g((y-403)/19.):env*g((x-306)/31.)*g((y-417)/17.);
 a[j]-=(k<50?.95:.88)*w/.75;a[j+1]+=(k<50?.6:-1.2)*w/.75;}
 if(id.contains("R53_Brow")&&k==104){
 // Keep the lower and upper offsets independent.
 a[j]+=(.92*g((y-201)/15.)-1.1*g((y-157)/14.))*ramp((x-420)/32.)/.75;
 }
 if(id.contains("Brow")&&(k>=162&&k<=165)){
 double w=g((x-486)/39.)*g((y-150)/36.);
 double dy=(k<164?-1:1)*6.86*(k==162||k==165?.35:1);
 a[j+1]+=dy*w/.75;}
 }} // Limit each key to keep triangle orientation and at least 12 percent of initial area.
 for(int j=0;j<a.length;j++)peak=max(peak,abs(a[j]-form.getPositions()[j]));
 if(peak>0){
 var ix=core.findDrawableView(id).getIndices();var p=form.getPositions();
 for(int step=0;step<12;step++){
 boolean ok=true;
 for(int j=0;j<ix.length;j+=3){
 int l=2*ix[j],b=2*ix[j+1],r=2*ix[j+2];
 double orig=(p[b]-p[l])*(p[r+1]-p[l+1])-(p[b+1]-p[l+1])*(p[r]-p[l]);
 double area=(a[b]-a[l])*(a[r+1]-a[l+1])-(a[b+1]-a[l+1])*(a[r]-a[l]);
 if(orig!=0&&area/orig<.12)ok=false;}
 if(ok)break;
 System.out.println("attenuate "+id+" "+k);for(int j=0;j<a.length;j++)a[j]=(p[j]+a[j])*.5f;peak*=.5;}
 form.setPositions(a);}
 if(peak>0||alpha!=form.getOpacity())log.println(id+","+k+","+peak+","+alpha+","+form.getOpacity());
 }}}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R72.cmo3"),false))throw new IOException();}
 public static void main(String[] args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
