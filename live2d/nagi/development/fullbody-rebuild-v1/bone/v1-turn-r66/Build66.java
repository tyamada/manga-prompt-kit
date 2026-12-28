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
class Build66{
 static double g(double x){return exp(-x*x);}
 static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
 static double[][] target=new double[193][];
 static double residual(int k,int col){
 double s=0,n=0;for(int i=0;i<=192;i++)if(target[i]!=null){double w=g((i-k)/4.8);s+=w*target[i][col];n+=w;}return s/n;}
 static void build(File dir)throws Exception{
 var path=dir.toPath().resolve("../v1-turn-r65");
 var m=CModelSource.Companion.a(path.resolve("NagiV1R65.cmo3").toFile(),false);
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
 if(neck||collar){
 var q=world.get(id+k);if(q==null||q.length!=a.length)throw new Error(id);
 double xx=0,yy=0,xy=0,ux=0,uy=0,vx=0,vy=0;
 for(int j=2;j<a.length;j+=2){double x=q[j]-q[0],y=q[j+1]-q[1],u=a[j]-a[0],v=a[j+1]-a[1];xx+=x*x;xy+=x*y;yy+=y*y;ux+=x*u;uy+=y*u;vx+=x*v;vy+=y*v;}
 double den=xx*yy-xy*xy;
 for(int j=0;j<a.length;j+=2){
 double x=q[j],y=q[j+1],left=g((k-46)/17.),right=g((k-142)/16.);
 double dx=0,dy=0;
 if(collar){double sign=id.endsWith("_R")?-1:1;
 double w=g((x-(sign<0?342:449))/44.)*(1-ramp((y-472)/48.));
 dx=sign*(sign<0?11.8*right:8.4*left+3.4*right)*w;dy=(sign<0?4.5*right:3.0*left+2*right)*w;}
 else{double w=ramp((y-405)/46.)*(1-ramp((y-480)/46.));
 dx=w*(left*(4-2*(x-392)/105.)-right*3.3);}
 a[j]+=((ux*yy-uy*xy)*dx+(uy*xx-ux*xy)*dy)/den;
 a[j+1]+=((vx*yy-vy*xy)*dx+(vy*xx-vx*xy)*dy)/den;}}
 if(line&&alpha>0){
 int f=2*Integer.parseInt(id.substring(10));
 double l=residual(k,0),c=residual(k,1),r=residual(k,2);
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 double jaw=(l+(c-l)*ramp((x-335)/55.)+(r-c)*ramp((x-390)/55.));
 double w=ramp((y-350)/66.)*ramp((x-254)/61.)*(1-ramp((x-465)/58.))*ramp(min(k,192-k)/10.);
 a[j+1]+=.46*(1-.92*g((k-131)/5.))*max(-4,min(4,jaw))*w/.75;
 double ear=g((x-479)/49.)*g((y-348)/54.)*g((k-33)/4.);
 a[j]+=(f-k)*ear*3.25/.75;
 }
 if(k==33)form.setOpacity(f==32?.91f:.36f);
 if(k==131)form.setOpacity(f==130?.85f:.39f);if(k==191)form.setOpacity(.63f);
 }
 if(id.equals("JawLine")&&k>=184)form.setOpacity((float)(alpha+(1-alpha)*.53*ramp((k-184)/6.)));
 if(id.matches("Detail51_(EarR|R53_ShortSide_L)_(15|17)")&&k>=28&&k<=38){
 double w=g((k-33)/3.7);
 form.setOpacity((float)(alpha*(1-.34*w)));
 if(alpha>0&&id.contains("EarR"))for(int j=0;j<a.length;j+=2)a[j]+=(id.endsWith("_15")?-2.5:1.7)*w*g((a[j+1]*.75-137-337)/95.)/.75;}



 if(front&&alpha>0&&(k>=180||k>=127&&k<=131)){
 double dx=5*g((k-184)/1.05)-10*g((k-186)/1.45)-8.7*g((k-188)/1.25)+2*g((k-190)/1.1)-3.2*g((k-130)/1.8)-2.8*g((k-131)/.6);
 double dy=-2*g((k-185)/1.8)-1.8*g((k-131)/1.6);
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 double w=g((x-(k>165?461:499))/52.)*g((y-153)/42.)*(1-ramp((y-179)/42.))*ramp((y-75)/45.);
 a[j]+=w*dx/.75;a[j+1]+=w*dy/.75;}}
 for(int j=0;j<a.length;j++)peak=max(peak,abs(a[j]-form.getPositions()[j]));
 if(peak>0)form.setPositions(a);
 if(peak>0||alpha!=form.getOpacity())log.println(id+","+k+","+peak+","+alpha+","+form.getOpacity());
 }}}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R66.cmo3"),false))throw new IOException();}
 public static void main(String[] args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
