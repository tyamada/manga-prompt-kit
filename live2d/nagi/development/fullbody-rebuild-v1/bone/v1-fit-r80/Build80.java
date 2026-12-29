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
class Build80{
 static double ramp(double u){u=min(1,max(0,u));return u*u*(3-2*u);}
 static double bell(double t,double c,double w){return exp(-pow((t-c)/w,2));}
 static double[] move(int t,String id,double x,double y){
  if(!id.endsWith("_R")||y<300)return null;
  double gain=ramp((t-125)/5.)*ramp((162-t)/5.);
  double open=ramp((t-132)/5.)*ramp((161-t)/5.);
  double key=bell(t,141,.82);
  double outward=bell(t,142.65,1.23),early=bell(t,139.35,1.35);
  double held=ramp((t-142)/4.);
  double cx=143-10*bell(t,137.5,2)+10*ramp((t-139)/7.)-6*ramp((t-155)/5.);
  double cy=353+12*ramp((t-137)/4.);
  double u=x-cx,v=y-cy;
  double shift=-1.4-3.7*outward-2.5*early+4.0*key+2*ramp((t-154)/4.);
  double up=-3.6*bell(t,131,2.7)+1.1*held-1.4*outward;
  double dx=0,dy=0;
  if(id.matches(".*(HandBack|Wrist|Finger|Palm|Dorsal).*")){
   double leverage=ramp((-u-7)/50.);
   dx=shift+open*leverage*(-2.4*outward-1.4*early+1.4*key);
   dy=up+open*(-.049*bell(t,141,.98)+.126*held+.086*early+.076*outward+.071*bell(t,137,1.6))*(u+5);
   double close=id.contains("index")?4.6:id.contains("middle")?1.65:id.contains("ring")?-1.55:id.contains("little")?-4.5:0;
   double amount=close*(.34+.66*open)*(1-.27*key);
   dx+=amount*(.27+.38*(1-open));dy+=amount*(.87+.13*open);
  }else{
   double w=ramp((y-304)/35.)*ramp((209-x)/25.);
   double cuff=ramp((32-u)/24.);
   dx=shift*(.50+.50*cuff);
   dy=up;
   if(id.contains("Cuff")){
    dx+=.175*(u+2)+(.085+.18*bell(t,141,.83)-.07*early)*v+.013*v*v-1.65;
    dy+=.095*v+(.14-.12*key)*(u+2);
   }else{
    double lower=ramp((v+5)/21.);
    double outer=ramp((u-27)/20.);
    dx+=-2.4*bell(v,5,16)*cuff+2.8*bell(v,10,12)*outer;
    dy+=cuff*bell(v,-25,15)*8.0+lower*(4.6*bell(u,26,13)-3.4*outer-3.6*bell(u,6,7));
    dy+=held*(2.6-1.1*cuff)+1.5*key;
    dx+=5.2*cuff*bell(v,-24,14);
   }
   dx*=w;dy*=w;
  }
  return new double[]{dx*gain,dy*gain};
 }
 static double area(float[] p,int i,int j,int k){
  return (p[j]-p[i])*(p[k+1]-p[i+1])-(p[j+1]-p[i+1])*(p[k]-p[i]);
 }
 public static void main(String[] args){
  try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void run(Path dir)throws Exception{
  var prev=dir.resolve("../v1-fit-r79");
  var m=CModelSource.Companion.a(prev.resolve("NagiV1R79.cmo3").toFile(),false);
  var core=Probe.load(prev);
  var frame=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get();
  float initial=frame.getDefaultValue();
  try(var log=new PrintWriter(dir.resolve("changes.csv").toFile())){
   log.println("frame,id,group,peakRequestedPx,attenuation");
   for(int t=126;t<162;t++){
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
  if(!m.saveModel(dir.resolve("NagiV1R80.cmo3").toFile(),false))throw new IOException();
 }
}
