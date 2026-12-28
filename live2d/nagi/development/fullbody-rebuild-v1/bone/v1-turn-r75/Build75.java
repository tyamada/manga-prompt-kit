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
class Build75{
  static double g(double x){return exp(-x*x);}
 static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
 static void build(File dir)throws Exception{
 var path=dir.toPath().resolve("../v1-turn-r74");
 var m=CModelSource.Companion.a(path.resolve("NagiV1R74.cmo3").toFile(),false);
 Motion.load(path);
 var core=Probe.load(path);
 try(var log=new PrintWriter(new File(dir,"changes.csv"))){
 log.println("id,k,maxLocalDelta,alphaBefore,alphaAfter");
 for(var mesh:m.getAllArtMeshes()){
 String id=mesh.getId().toString();
 boolean line=id.startsWith("Contour45_"),bang=id.matches("(Skin55_)?(Detail51_R53_Brow_.*|Part40_TurnLeft|Fringe48_FineR_.*)")&&mesh.getTargetDeformerId()==null;
  if(!line&&!bang&&!id.matches("Under_Profile|Under_TurnCap"))continue; var forms=mesh.getKeyforms();
 if(mesh.getKeyformGridSource().getKeyformBindings().isEmpty())continue;
 var keys=mesh.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
 for(int i=0;i<keys.size();i++){
 int k=round((keys.get(i)-398)*2);if(k<=0||k>=192)continue;
 var form=forms.get(i);float alpha=form.getOpacity();var a=form.getPositions().clone();double peak=0;
 if(id.equals("Under_Profile")&&(k<10||k>188))form.setOpacity(1);
 if(id.equals("Detail51_R53_Brow_94")&&(k==189||k==190)){form.setOpacity(k==189?.29f:.58f);} if(k==153&&id.equals("Detail51_R53_Brow_78"))form.setOpacity(.594f); if(form.getOpacity()>0&&(line||bang)){
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 if(id.contains("Brow")&&(k==189||k==190)){double u=g((x-449)/40.)*g((y-144)/40.);a[j+1]-=(k==189?2:3)*u/.75;} if(line&&k>=32&&k<=38){
 double w=g((k-35)/1.6)*g((x-343)/33.)*g((y-425)/22.);
 a[j+1]+=2.35*w/.75;}
 if(id.contains("Brow")&&k>=65&&k<=68){
 double w=ramp((y-155)/25.)*(1-ramp((y-201)/22.))*g((x-401)/47.);
 a[j]+=(k==68?.8:k==66?-1.6:-1.)*w/.75;}
 if(id.contains("Brow")&&(k==126||k==130||k==131||k==153)){
 double w=g((x-(k==153?526:k==126?486:502))/43.)*g((y-154)/34.);
 double dy=k==153?-7:k==126?-5.16:k==130?4.48:-1.35;
 a[j+1]+=dy*w/.75;
 if(k==153)a[j]-=3.*w/.75;}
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
 if(!m.saveModel(new File(dir,"NagiV1R75.cmo3"),false))throw new IOException();}
 public static void main(String[] args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
