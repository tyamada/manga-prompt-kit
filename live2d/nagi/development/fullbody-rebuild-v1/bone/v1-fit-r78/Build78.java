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
class Build78{
 record Control(double x,double y,double dx,double dy,double sy){}
 static Map<Integer,Map<String,Control>> track=new HashMap<>();
 static String group(String id){
  if(id.matches("Lip(Upper|Lower)|Swap_(Teeth|Tongue|LipOpen|MouthInside)"))return "mouth";
  String side=id.endsWith("_R")?"R":"L";
  if(id.matches("(Under_)?(Iris|Sclera|Glint|LidFold|LashUpper|LashLower|Swap_ClosedLid)_[RL]"))return "eye."+side;
  if(id.matches("((Under_)?(Edge_)?(UpperArm|UpperSleeve|Elbow|Forearm|Cuff.*|HandBack|Wrist|Finger_.*)|Swap_(Palm|Dorsal)_.*)_[RL]"))return "arm."+side;
  return "";
 }
 static double[] move(Map<String,Control> map,String g,double x,double y){
  var p=map.get(g);
  if(p!=null)return new double[]{p.dx,p.dy+(y-p.y)*(p.sy-1)};
  if(!g.startsWith("arm."))return null;
  String side=g.substring(4);
  double dx=0,dy=0,sum=0;
  for(String label:new String[]{"elbow","wrist","palm","middleTip"}){
   p=map.get(label+"."+side);if(p==null)continue;
   double r=hypot(x-p.x,y-p.y);
   double w=1/(1+pow(r/42.,3));
   dx+=p.dx*w;dy+=p.dy*w;sum+=w;
  }
  if(sum==0)return null;
  double gain=min(1,sum/.46)/sum;
  return new double[]{dx*gain,dy*gain};
 }
 static double area(float[] p,int i,int j,int k){
  return (p[j]-p[i])*(p[k+1]-p[i+1])-(p[j+1]-p[i+1])*(p[k]-p[i]);
 }
 public static void main(String[] args){
  try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void run(Path dir)throws Exception{
  var rows=Files.readAllLines(dir.resolve("fit.csv"));
  for(String s:rows.subList(1,rows.size())){
   var q=s.split(",");double[] p=Arrays.stream(q,2,7).mapToDouble(Double::parseDouble).toArray();
   track.computeIfAbsent(Integer.parseInt(q[0]),i->new HashMap<>()).put(q[1],new Control(p[0],p[1],p[2],p[3],p[4]));
  }
  var prev=dir.resolve("../v1-turn-r77");
  var m=CModelSource.Companion.a(prev.resolve("NagiV1R77.cmo3").toFile(),false);
  var core=Probe.load(prev);
  var frame=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get();
  try(var log=new PrintWriter(dir.resolve("hair.csv").toFile())){
   log.println("id,frame,from,to");
   for(var d:m.getAllArtMeshes()){
    String id=d.getId().toString();
    boolean rest=id.startsWith("RestHair_");
    if(!rest&&!id.matches("(Tip_|Under_Edge_)?Hair_.*"))continue;
    var grid=d.getKeyformGridSource().getKeyformBindings();if(grid.size()!=1)continue;
    var times=grid.get(0).getKeys();
    for(int i=0;i<times.size();i++){
     float t=times.get(i);
     if(t>=390&&t<=503||t<15||t>=566)continue;
     var f=d.getKeyforms().get(i);float value=rest?1:0;
     if(f.getOpacity()!=value){log.println(id+","+t+","+f.getOpacity()+","+value);f.setOpacity(value);}
    }
   }
  }
  float initial=frame.getDefaultValue();
  try(var log=new PrintWriter(dir.resolve("changes.csv").toFile())){
   log.println("frame,id,group,peakRequestedPx,attenuation");
   for(int t=0;t<567;t++){
    var map=track.get(t);if(map==null)continue;
    frame.setDefaultValue(t);var model=m.createModelInstance(RenderType.NORMAL);
    for(var d:m.getAllArtMeshes()){
     String id=d.getId().toString();String g=group(id);if(g.isEmpty()||d.getTargetDeformerId()==null)continue;
     if(!map.containsKey(g)&&(!g.startsWith("arm.")||!map.containsKey("wrist."+g.substring(4))))continue;
     var bindings=d.getKeyformGridSource().getKeyformBindings();if(bindings.size()!=1)continue;
     var keys=bindings.get(0).getKeys();if(keys.size()!=379&&keys.size()!=524)continue;
     int index=keys.indexOf((float)t);if(index<0)continue;
     var form=d.getKeyforms().get(index);
     var def=model.getDeformer(d.getTargetDeformerId());
     var p=form.getPositions();var q=p.clone();double peak=0;
     for(int i=0;i<p.length;i+=2){
      var pt=def.transformLocalToCanvas(new GVector2(p[i],p[i+1]),new GVector2(),0);
      var v=move(map,g,pt.getX()/4.,pt.getY()/4.);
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
  if(!m.saveModel(dir.resolve("NagiV1R78.cmo3").toFile(),false))throw new IOException();
 }
}
