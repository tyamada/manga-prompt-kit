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
class Build79{
 static double ramp(double u){u=min(1,max(0,u));return u*u*(3-2*u);}
 static double[] move(int t,String id,double x,double y){
  double lift=ramp((t-106)/15.)*ramp((188-t)/16.);
  boolean right=id.endsWith("_R");
  if(y<285){
   double ax=right?177:343;
   double h=right?252:253;
   double v=.49*log1p(exp((h-y)/4))*4*exp(-pow((x-ax)/21,2));
   return new double[]{0,v*lift};
  }
  if(!right)return null;
  double hold=exp(-pow((t-141.)/3.2,2));
  double palm=exp(-pow((t-141.)/1.85,2));
  double cy=355+12*ramp((t-136)/5.)+4*ramp((t-151)/6.);
  double dx=0,dy=0;
  if(id.matches(".*(HandBack|Wrist|Finger|Palm|Dorsal).*")){
   double u=x-135,v=y-365;
   dx=palm*(6-.095*u-.105*v);
   dy=palm*(1.7+.09*u-.225*v);
  }else{
   double w=ramp((y-310)/34.)*ramp((205-x)/30.);
   double wrist=ramp((174-x)/35.);
   double v=y-cy;
   dx=w*(palm*6*wrist+hold*(.18*v+1.9*min(1,v*v/620.))*wrist);
   dy=w*(hold*(-.095*v+1.6+1.3*wrist)+palm*wrist*1.5);
   if(id.contains("Elbow")||id.contains("Forearm")){
    dx+=hold*2.6*exp(-pow((y-cy-9)/14,2))*ramp((x-155)/20.);
    dy+=hold*(9-13*pow((x-171)/24.,2))*ramp((y-cy)/16.)*ramp((x-140)/15.)*ramp((199-x)/12.);
   }
  }
  return new double[]{dx,dy};
 }
 static double area(float[] p,int i,int j,int k){
  return (p[j]-p[i])*(p[k+1]-p[i+1])-(p[j+1]-p[i+1])*(p[k]-p[i]);
 }
 public static void main(String[] args){
  try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void run(Path dir)throws Exception{
  var prev=dir.resolve("../v1-fit-r78");
  var m=CModelSource.Companion.a(prev.resolve("NagiV1R78.cmo3").toFile(),false);
  var core=Probe.load(prev);
  var frame=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get();
  float initial=frame.getDefaultValue();
  try(var log=new PrintWriter(dir.resolve("changes.csv").toFile())){
   log.println("frame,id,group,peakRequestedPx,attenuation");
   for(int t=106;t<189;t++){
    frame.setDefaultValue(t);var model=m.createModelInstance(RenderType.NORMAL);
    for(var d:m.getAllArtMeshes()){
     String id=d.getId().toString();String g=id.endsWith("_R")?"R":"L";
     if(!id.matches("((Under_)?(Edge_)?(Shoulder|UpperArm|UpperSleeve|Elbow|Forearm|Cuff.*|HandBack|Wrist|Finger_.*)|Swap_(Palm|Dorsal)_.*)_[RL]")||d.getTargetDeformerId()==null)continue;
     var bindings=d.getKeyformGridSource().getKeyformBindings();if(bindings.size()!=1)continue;
     var keys=bindings.get(0).getKeys();
     int index=keys.indexOf((float)t);if(index<0)continue;
     var form=d.getKeyforms().get(index);
     var def=model.getDeformer(d.getTargetDeformerId());
     var p=form.getPositions();var q=p.clone();double peak=0;
     for(int i=0;i<p.length;i+=2){
      var pt=def.transformLocalToCanvas(new GVector2(p[i],p[i+1]),new GVector2(),0);
      var v=move(t,id,pt.getX()/4.,pt.getY()/4.);
      if(v==null||hypot(v[0],v[1])<.005)continue;
      var a=def.transformCanvasToLocal(pt,new GVector2(),0);
      var b=def.transformCanvasToLocal(new GVector2((float)(pt.getX()+4*v[0]),(float)(pt.getY()+4*v[1])),new GVector2(),0);
      q[i]+=b.getX()-a.getX();q[i+1]+=b.getY()-a.getY();
      peak=max(peak,hypot(v[0],v[1]));
     }
     if(peak==0)continue;
     var ix=core.findDrawableView(id).getIndices();double scale=1;
     for(int step=0;step<12;step++){
      boolean good=true;
      for(int j=0;j<ix.length;j+=3){
       int l=ix[j]*2,b=ix[j+1]*2,r=ix[j+2]*2;
       double orig=area(p,l,b,r),now=area(q,l,b,r);
       if(!Double.isFinite(now)||orig!=0&&now/orig<.35)good=false;
      }
      if(good)break;
      scale*=.5;for(int j=0;j<q.length;j++)q[j]=(p[j]+q[j])*.5f;
     }
     if(scale<.01)continue;
     form.setPositions(q);log.println(t+","+id+","+g+","+peak+","+scale);
    }
    model.dispose();if(t%50==0)System.out.println(t);
   }
  }
  frame.setDefaultValue(initial);m.setup();m.createModelInstance(RenderType.NORMAL);
  if(!m.saveModel(dir.resolve("NagiV1R79.cmo3").toFile(),false))throw new IOException();
 }
}
