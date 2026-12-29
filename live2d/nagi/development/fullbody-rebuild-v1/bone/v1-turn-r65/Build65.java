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
class Build65{
 static double g(double x){return exp(-x*x);}
 static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
 static double[] cx=new double[193],fx=new double[193],fy=new double[193],wid=new double[193],low=new double[193];
 static double avg(double[] a,int k,double w){
 double n=0,s=0;for(int i=0;i<193;i++)if(!Double.isNaN(a[i])){double q=g((i-k)/w);n+=q;s+=q*a[i];}return s/n;}
 static void build(File dir)throws Exception{
 var path=dir.toPath().resolve("../v1-turn-r64");
 var m=CModelSource.Companion.a(path.resolve("NagiV1R64.cmo3").toFile(),false);
 var core=Probe.load(path);Motion.load(path);
 Arrays.fill(wid,Double.NaN);Arrays.fill(low,Double.NaN);
 for(String line:Files.readAllLines(dir.toPath().resolve("../v1-turn-r64-lines/lines.csv")).subList(1,194)){
 var r=line.split(",");int k=Integer.parseInt(r[0]);fx[k]=Double.parseDouble(r[12]);fy[k]=Double.parseDouble(r[13]);
 if(Double.parseDouble(r[3])==0){wid[k]=Double.parseDouble(r[37])-Double.parseDouble(r[17]);low[k]=Double.parseDouble(r[39])-Double.parseDouble(r[19]);}}
 var world=new HashMap<String,float[]>();
 for(int k=0;k<=192;k++){
 float t=398+k*.5f;
 Motion.apply(t,(id,v)->core.findParameterView(id).setValue(v));core.findParameterView("ParamBoneFrame").setValue(t);core.update();
 for(String id:new String[]{"Neck","ChinShadow","Under_Neck","Chin"}){
 var q=core.findDrawableView(id).getVertexPositions().clone();double l=999,r=-999;
 for(int j=0;j<q.length;j+=2){q[j]=390+1536*q[j];q[j+1]=1399-1536*q[j+1];l=min(l,q[j]);r=max(r,q[j]);}
 if(id.equals("Chin"))cx[k]=(r+l)/2;else world.put(id+k,q);
 }}
 try(var log=new PrintWriter(new File(dir,"changes.csv"))){
 log.println("id,k,maxLocalDelta,alphaBefore,alphaAfter");
 for(var mesh:m.getAllArtMeshes()){
 String id=mesh.getId().toString();boolean neck=id.matches("Neck|ChinShadow|Under_Neck"),line=id.startsWith("Contour45_"),jaw=id.matches("JawLine|Chin"),part=id.matches("(Skin55_)?Part40_(Front|TurnRight|TurnLeft)");
 if(!(neck||line||jaw||part||id.startsWith("Join41_")||id.equals("Detail51_Crown_94")))continue;
 var keys=mesh.getKeyformGridSource().getKeyformBindings().get(0).getKeys();var forms=mesh.getKeyforms();
 var raw=new ArrayList<float[]>();for(var f:forms)raw.add(f.getPositions().clone());
 for(int i=0;i<keys.size();i++){
 int k=round((keys.get(i)-398)*2);if(k<=0||k>=192)continue;
 var form=forms.get(i);float alpha=form.getOpacity();var a=raw.get(i).clone();double peak=0;
 if(neck){
 var q=world.get(id+k);if(q.length!=a.length)throw new Error(id);
 int far=0;for(int j=2;j<a.length;j+=2)if(abs(q[j]-q[0])>abs(q[far]-q[0]))far=j;
 double theta=atan2(a[far+1]-a[1],a[far]-a[0])-atan2(q[far+1]-q[1],q[far]-q[0]);
 for(int j=0;j<a.length;j+=2){
 double x=q[j],y=q[j+1],w=ramp((y-425)/50.)*(1-ramp((y-485)/51.));
 double dw=avg(wid,k,6)*.76+(1.26*avg(low,k,6)-avg(wid,k,6)*.76)*ramp((y-458)/19.);
 double dx=(x-393)/110*dw*w*ramp(min(k,192-k)/9.);
 a[j]+=dx*cos(theta)/.75;a[j+1]+=dx*sin(theta)/.75;}}
 if(jaw&&i>0&&i+1<raw.size()&&k>=6&&k<=186){
 double blend=.36+.5*g((k-131)/8.);
 for(int j=0;j<a.length;j++)a[j]+=blend*((raw.get(i-1)[j]+raw.get(i+1)[j])*.5-a[j]);
 if(id.equals("JawLine"))form.setOpacity((float)(alpha*(1-.48*g((k-130)/10.))));}
 if(line){
 int f=2*Integer.parseInt(id.substring(10));if(abs(k-f)>1||alpha==0)continue;
 double move=avg(cx,k,5.5)-cx[f],dx=avg(fx,k,3.4)-fx[f],dy=avg(fy,k,3.4)-fy[f];
 for(int j=0;j<a.length;j+=2){
 double x=a[j]*.75-378,y=a[j+1]*.75-137;
 double chin=ramp((y-300)/110.)*g((x-cx[f])/162.);
 double fore=g((x-fx[f])/55.)*(1-ramp((y-160)/67.));
 a[j]+=(chin*move*.96+fore*max(-8,min(8,dx))*.75)/.75;
 a[j+1]+=fore*max(-6,min(6,dy))*.6/.75;}
 if(k!=f)form.setOpacity(k<f?.45f:.76f);}
 if(part){
 double shift=.75*(avg(fx,k,4.)-fx[k]);
 for(int j=0;j<a.length;j+=2){double x=a[j]*.75-378,y=a[j+1]*.75-137;
 a[j]+=max(-6,min(6,shift))*g((x-fx[k])/45.)*g((y-154)/58.)/.75;}
 if(id.endsWith("Front"))form.setOpacity((float)min(1,alpha+.04*g((k-130)/2.8)));}

 if(id.equals("Join41_64")&&((k>=126&&k<=134)||k>=182)){
 double tx=avg(fx,k,4.2),ty=avg(fy,k,4.2);
 double[][] guide={{126,484,156,.22},{128,489,154,1},{130,498,157,.96},{132,508,164,.9},{134,519,169,.35},{182,457,149,.3},{184,458,150,.89},{186,458,148,1},{188,454,144,1},{190,450,141,.61}};
 for(var r:guide)if(k==r[0]){tx=r[1];ty=r[2];form.setOpacity((float)r[3]);}
 for(int j=0;j<a.length;j+=2){a[j]+=(tx-490)/.75;a[j+1]+=(ty-155)/.75;}
 }

 if(id.equals("Detail51_Crown_94")&&k>=186)form.setOpacity((float)(alpha*(1-.68*ramp((k-185)/3.))));
 for(int j=0;j<a.length;j++)peak=max(peak,abs(a[j]-raw.get(i)[j]));
 if(peak>0)form.setPositions(a);
 if(peak>0||alpha!=form.getOpacity())log.println(id+","+k+","+peak+","+alpha+","+form.getOpacity());
 }}}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R65.cmo3"),false))throw new IOException();}
 public static void main(String[] args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
