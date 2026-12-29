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
class Build67{
 static double g(double x){return exp(-x*x);}
 static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
 static double[][] target=new double[193][];
 static double residual(int k,int col){
 double s=0,n=0;for(int i=0;i<=192;i++)if(target[i]!=null){double w=g((i-k)/4.8);s+=w*target[i][col];n+=w;}return s/n;}
 static void build(File dir)throws Exception{
 var path=dir.toPath().resolve("../v1-turn-r66");
 var m=CModelSource.Companion.a(path.resolve("NagiV1R66.cmo3").toFile(),false);
 var core=Probe.load(path);Motion.load(path);
 for(String s:Files.readAllLines(dir.toPath().resolve("target.csv")).subList(1,36)){
 var r=s.split(",");int k=Integer.parseInt(r[0]);target[k]=new double[]{Double.parseDouble(r[1]),Double.parseDouble(r[2]),Double.parseDouble(r[3])};}
 var world=new HashMap<String,float[]>();
 for(int k=0;k<=192;k+=2){
 float t=398+k*.5f;
 Motion.apply(t,(id,v)->core.findParameterView(id).setValue(v));core.findParameterView("ParamBoneFrame").setValue(t);core.update();
 for(String id:new String[]{"Neck","ChinShadow","Under_Neck","Collar_R","Collar_L","Under_Collar_R","Under_Collar_L"}){
 var q=core.findDrawableView(id).getVertexPositions().clone();
 for(int j=0;j<q.length;j+=2){q[j]=390+1536*q[j];q[j+1]=1399-1536*q[j+1];}world.put(id+k,q);}}
 try(var log=new PrintWriter(new File(dir,"changes.csv"))){
 log.println("id,k,maxLocalDelta,alphaBefore,alphaAfter");
 for(var mesh:m.getAllArtMeshes()){
 String id=mesh.getId().toString();boolean collar=id.contains("Collar"),neck=id.matches("Neck|ChinShadow|Under_Neck"),line=id.startsWith("Contour45_");
 boolean front=id.matches("(Skin55_)?(Fringe48_.*|Part40_.*)|Join41_.*|Detail51_.*|Contour45_.*|Edge4[23]_.*")&&mesh.getTargetDeformerId()==null;
 if(!(neck||line||front||id.matches("(Under_)?Collar_[RL]|JawLine|(Skin55_)?Fringe48_FineR_(91|94|64|67)|Detail51_EarR_(15|17)|Detail51_R53_ShortSide_L_(15|17)|Join41_64|Part40_Front|Skin55_Part40_Front")))continue;
 var forms=mesh.getKeyforms();
 if(collar&&forms.size()==1){
 var original=forms.get(0);var ids=new ArrayList<CFormGuid>();float[] ts=new float[99];forms.clear();
 for(int n=0;n<99;n++){
 ts[n]=n==0?0:n==98?566:397+n;if(n==0){forms.add(original);ids.add(original.getGuid());continue;}var f=new CArtMeshForm();f.setPositions(original.getPositions().clone());f.setOpacity(original.getOpacity());f.setDrawOrder(original.getDrawOrder());f.setGuid(new CFormGuid(UUID.randomUUID()));forms.add(f);f.setup(m,mesh);ids.add(f.getGuid());}
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var grid=mesh.getKeyformGridSource();grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,ts)),ids);}
 if(mesh.getKeyformGridSource().getKeyformBindings().isEmpty())continue;
 var keys=mesh.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
 for(int i=0;i<keys.size();i++){
 int k=round((keys.get(i)-398)*2);if(k<=0||k>=192)continue;
 var form=forms.get(i);float alpha=form.getOpacity();var a=form.getPositions().clone();double peak=0;
 if(neck||collar){if(k<126||k>158)continue;
 var q=world.get(id+k);if(q==null||q.length!=a.length)throw new Error(id);
 double xx=0,yy=0,xy=0,ux=0,uy=0,vx=0,vy=0;
 for(int j=2;j<a.length;j+=2){double x=q[j]-q[0],y=q[j+1]-q[1],u=a[j]-a[0],v=a[j+1]-a[1];xx+=x*x;xy+=x*y;yy+=y*y;ux+=x*u;uy+=y*u;vx+=x*v;vy+=y*v;}
 double den=xx*yy-xy*xy;
 for(int j=0;j<a.length;j+=2){
 double x=q[j],y=q[j+1],left=0,right=g((k-141)/11.)*ramp((k-125)/6.)*ramp((159-k)/6.);
 double dx=0,dy=0;
 if(collar){double sign=id.endsWith("_R")?-1:1;
 double w=g((x-(sign<0?342:449))/44.)*(1-ramp((y-472)/48.));
 dx=sign*(sign<0?5.0*right:2.7*right)*w;dy=(sign<0?2.3*right:1.4*right)*w;}
 else{double w=ramp((y-405)/46.)*(1-ramp((y-480)/46.));
 dx=w*right*ramp((y-456)/19.)*(x-395)*.037;}
 a[j]+=((ux*yy-uy*xy)*dx+(uy*xx-ux*xy)*dy)/den;
 a[j+1]+=((vx*yy-vy*xy)*dx+(vy*xx-vx*xy)*dy)/den;}}
 if(line&&alpha>0){
 int f=2*Integer.parseInt(id.substring(10));
 if(k==33){
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 a[j]+=(f-k)*1.1*g((x-480)/45.)*g((y-349)/56.)/.75;}
 form.setOpacity(f==32?.84f:.48f);}
 if(k==191)form.setOpacity(.63f);
 if(k>=187&&k<=191){
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 a[j+1]-=(k==190?2.30:k==191?1.02:.70*g((k-189)/1.15))*g((x-396)/46.)*g((y-443)/20.)/.75;}}
 }
 if(id.equals("JawLine")&&k>=184)form.setOpacity((float)(alpha+(1-alpha)*.42*ramp((k-184)/5.)));
 if(id.matches("Detail51_(EarR|R53_ShortSide_L)_(15|17)")&&k>=28&&k<=38)
 form.setOpacity((float)(alpha*(1-.26*g((k-33)/1.35))));
 if(front&&alpha>0&&k>=125&&k<=135){
 double dx=k==131?-.8:0;
 double dy=k==131?-5.2:k==126?-3.6:0;
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 double w=g((x-499)/49.)*g((y-158)/35.)*(1-ramp((y-178)/37.))*ramp((y-80)/43.);
 a[j]+=w*dx/.75;a[j+1]+=w*dy/.75;}}
 for(int j=0;j<a.length;j++)peak=max(peak,abs(a[j]-form.getPositions()[j]));
 if(peak>0)form.setPositions(a);
 if(peak>0||alpha!=form.getOpacity())log.println(id+","+k+","+peak+","+alpha+","+form.getOpacity());
 }}}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R67.cmo3"),false))throw new IOException();}
 public static void main(String[] args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
