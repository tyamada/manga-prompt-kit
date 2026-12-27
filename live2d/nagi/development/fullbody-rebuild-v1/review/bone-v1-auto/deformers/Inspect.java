package fresh;
import com.live2d.sdk.cubism.core.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.deformer.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.graphics3d.rendering.RenderType;
import com.live2d.graphics3d.type.GVector2;
public class Inspect{
 static double scale=3718./930;
 static double x(float u){return 2048*u/scale;}
 static double y(float v){return (-2048*v+2048-3900)/scale+930;}
 record Pixel(int a,int b,int c,double u,double v){
  double at(float[] p,int axis){return p[a+axis]*(1-u-v)+p[b+axis]*u+p[c+axis]*v;}
 }
 record Piece(CubismDrawableView d,ArrayList<Pixel> pts){}
 public static void main(String[] args)throws Exception{
  try{run(Path.of(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void run(Path dir)throws Exception{
  var art=dir.resolve("../../../artwork/parts-v1");
  var moc=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../../../bone/v1-auto/viewer/Nagi.moc3")));
  var model=moc.instantiateModel();var param=model.findParameterView("ParamBoneFrame");
  param.setValue(0);model.update();
  var pieces=new HashMap<String,ArrayList<Pixel>>();
  for(String line:Files.readAllLines(art.resolve("manifest.csv")).subList(1,338)){
   var r=line.split(",");String name=r[1];
   if(!name.matches("(Swap_.*|Forearm_R|UpperSleeve_R|Face|ShoulderLine_R|Finger_.*|Shoulder_.*|Elbow_.*|HandBack_.*|Wrist_.*|Chin|Nose|Iris_.*|Ear_.*|Lip.*|Hair_Crown_.*|Hair_LongSide_.*|Hair_BangLong_C|Cuff_.*|Knee_.*|Pleat_5|Brow_.*|LashUpper_.*|LashLower_.*)"))continue;
   var image=ImageIO.read(art.resolve("parts/"+r[2]+"/"+name+".png").toFile());
   int left=Integer.parseInt(r[5])-320,top=Integer.parseInt(r[6])-51;
   var d=model.findDrawableView(name);var p=d.getVertexPositions();var ix=d.getIndices();
   var pts=new ArrayList<Pixel>();
   for(int j=0;j<image.getHeight();j++)for(int i=0;i<image.getWidth();i++){
    if((image.getRGB(i,j)>>>24)<100)continue;
    for(int h=0;h<ix.length;h+=3){
     int a=ix[h]*2,b=ix[h+1]*2,c=ix[h+2]*2;
     double X=x(p[a]),Y=y(p[a+1]),q=left+i+.5-X,r0=top+j+.5-Y;
     double bx=x(p[b])-X,by=y(p[b+1])-Y,cx=x(p[c])-X,cy=y(p[c+1])-Y,det=bx*cy-by*cx;
     double u=(q*cy-r0*cx)/det,v=(bx*r0-by*q)/det;
     if(u>=-.0001&&v>=-.0001&&u+v<=1.0001){pts.add(new Pixel(a,b,c,u,v));break;}
    }
   }
   if(pts.size()==0)throw new IOException(name);
   pieces.put(name,pts);
  }
  Path base=dir.resolve("../../../");
  for(String row:Files.readAllLines(base.resolve("rigs/v1/Bone/tree.csv")).subList(1,383)){
   String[] r=row.split(",");tree.put(r[0],r);
  }
  var src=CModelSource.Companion.a(base.resolve("bone/v1-auto/NagiBoneAutoV1.cmo3").toFile(),false);
  var driver=src.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get();
  var meshes=new ArrayList<Layer>();
  for(String s:Files.readAllLines(base.resolve("bone/v1/meshes.csv")).subList(1,338)){
   var r=s.split(",");meshes.add(new Layer(r[0],r[2],pieces.get(r[0])));
  }
  try(var details=new PrintWriter("deform-detail.csv");var counts=new PrintWriter(dir.resolve("frames.csv").toFile())){
   counts.println("total,visible,warpChangedMeshes,meshCorrected,gridInvertedCorners,peakAngleStep,stepDriver,peakRoundTrip");
   details.println("total,name,opacity,rotation,warp,rX,rY,wX,wY,finalX,finalY,rWidth,rHeight,wWidth,wHeight,endWidth,endHeight,maxWarp,maxCorrection,outside");
   for(int t=0;t<567;t++){
    driver.setDefaultValue(t);var m=src.createModelInstance(RenderType.NORMAL);
    double step=0;String who="-";int inv=0;
    for(var d:m.getAllDeformers()){
     String id=d.getId().toString();
     var stats=defs.computeIfAbsent(id,k->new Stat());
     if(d instanceof CRotationDeformer r){
      var z=r.getInterpolatedForm();
      double a=z.getAngle();double change=t==0?0:Math.abs(a-stats.prev);
      if(change>step){step=change;who=id;}
      if(change>stats.maxStep){stats.maxStep=change;stats.t=t;}
      stats.prev=a;stats.min=Math.min(stats.min,a);stats.max=Math.max(stats.max,a);
      stats.minScale=Math.min(stats.minScale,z.getScale());stats.maxScale=Math.max(stats.maxScale,z.getScale());
      stats.track(new float[]{z.getOriginX(),z.getOriginY(),z.getAngle(),z.getScale()});
     }else{
      var w=(CWarpDeformer)d;
      stats.track(w.getInterpolatedForm().getPositions());
      float[] v=w.getCalculatedForm().getPositions();
      if(v.length!=18)throw new IOException(id);
      if(t==0)stats.grid=v.clone();
      for(int j:new int[]{0,2,6,8})for(int[] c:new int[][]{{0,2,6},{2,8,0},{8,6,2},{6,0,8}}){
       double ratio=det(v,j,c)/det(stats.grid,j,c);
       if(!Double.isFinite(ratio))throw new IOException(id);
       if(ratio<=0){inv++;stats.flips++;}
       if(ratio<stats.min){stats.min=ratio;stats.t=t;}
       stats.max=Math.max(stats.max,ratio);
      }
     }
    }
    int visible=0,warp=0,correct=0;double err=0;
    for(var l:meshes){
     var mesh=m.getArtMesh(new CDrawableId(l.id));var form=mesh.getCalculatedForm();
     var rot=m.getDeformer(new CDeformerId(l.r));var par=m.getDeformer(new CDeformerId(l.parent));
     if(!mesh.getSource().getTargetDeformerGuid().equals(par.getGuid()))throw new IOException(l.id);
     float[] p=form.getPositions();
     if(t==0){
      l.rotate=convert(rot,p,true);l.local=convert(par,p,true);
      if(!l.r.equals(l.parent))for(int i=0;i<p.length;i+=2)if(l.local[i]<-.001||l.local[i]>1.001||l.local[i+1]<-.001||l.local[i+1]>1.001)l.outside++;
     }
     if(form.getOpacity()<.001)continue;
     visible++;
     float[] a=convert(rot,l.rotate,false),b=convert(par,l.local,false);
     double dw=maxDelta(a,b),dm=maxDelta(b,p);
     if(t==0&&Math.max(dw,dm)>.01)throw new IOException("rest "+l.id+" "+dw+" "+dm);
     if(dw>.05)warp++;if(dm>.05)correct++;
     err=Math.max(err,maxDelta(convert(par,mesh.getInterpolatedForm().getPositions(),false),p));
     if(l.pts==null)continue;
     var u=l.center(a);var v=l.center(b);var w=l.center(p);
     details.printf(Locale.ROOT,"%d,%s,%.4f,%s,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%.4f,%.4f,%d%n",t,l.id,form.getOpacity(),l.r,l.r.equals(l.parent)?"-":l.parent,u[0],u[1],v[0],v[1],w[0],w[1],u[2],u[3],v[2],v[3],w[2],w[3],dw,dm,l.outside);
    }
    counts.println(t+","+visible+","+warp+","+correct+","+inv+","+step+","+who+","+err);counts.flush();
    m.dispose();if(t%100==0)System.out.println("PASS "+t+" "+err+" "+inv);
   }
  }
  try(var out=new PrintWriter(dir.resolve("drivers.csv").toFile())){
   out.println("deformer,type,input,meshesBelow,changedFrames,minimum,maximum,maxAngleStep,extremeFrame,flipCorners,minScale,maxScale");
   for(var entry:defs.entrySet()){
    var id=entry.getKey();var s=entry.getValue();var row=tree.get(id);boolean rot=row[2].equals("R");
    out.println(id+","+row[2]+","+row[3]+","+below.getOrDefault(id,0)+","+s.changed+","+s.min+","+s.max+","+(rot?s.maxStep:"")+","+s.t+","+s.flips+","+(rot?s.minScale+","+s.maxScale:","));
   }
  }
  System.out.println("PASS done");
 }
 static Map<String,String[]> tree=new LinkedHashMap<>();
 static Map<String,Integer> below=new HashMap<>();
 static Map<String,Stat> defs=new TreeMap<>();
 static class Stat{
  int t,flips,changed;double min=1e20,max=-1e20,minScale=1e20,maxScale=-1e20,maxStep,prev;
  float[] grid,initial;
  void track(float[] v){
   if(initial==null)initial=v.clone();
   for(int i=0;i<v.length;i++)if(Math.abs(v[i]-initial[i])>.0001){changed++;break;}
  }
 }
 static double det(float[] p,int j,int[] c){
  int a=j+c[0],b=j+c[1],d=j+c[2];
  return (p[b]-p[a])*(p[d+1]-p[a+1])-(p[d]-p[a])*(p[b+1]-p[a+1]);
 }
 static float[] convert(ACDeformer d,float[] p,boolean reverse){
  float[] result=new float[p.length];
  for(int i=0;i<p.length;i+=2){
   var v=new GVector2(p[i],p[i+1]);var q=reverse?d.transformCanvasToLocal(v,new GVector2(),0):d.transformLocalToCanvas(v,new GVector2(),0);
   result[i]=q.getX();result[i+1]=q.getY();
  }return result;
 }
 static double maxDelta(float[] p,float[] q){
  double mx=0;
  for(int i=0;i<p.length;i+=2)mx=Math.max(mx,Math.hypot(p[i]-q[i],p[i+1]-q[i+1])/scale);
  return mx;
 }
 static class Layer{
  String id,parent,r;float[] rotate,local;List<Pixel> pts;int outside;
  Layer(String name,String target,List<Pixel> pixels){
   id=name;parent=target;pts=pixels;
   for(String k=parent;!k.equals("-");k=tree.get(k)[1]){
    if(r==null&&tree.get(k)[2].equals("R"))r=k;
    below.merge(k,1,Integer::sum);
   }
   if(pts!=null&&(name.endsWith("_R")||name.endsWith("_L"))&&name.matches(".*(_DIP|_IP|Cuff)_[RL]")||name.equals("Chin"))pts=pts.subList((int)Math.floor(pts.size()*.85),pts.size());
  }
  double[] center(float[] p){
   double sx=0,sy=0,x0=1e6,y0=1e6,x1=-1e6,y1=-1e6;
   for(var z:pts){double x=(z.at(p,0)-1024)/scale,y=930+(z.at(p,1)-3900)/scale;
    sx+=x;sy+=y;x0=Math.min(x,x0);x1=Math.max(x,x1);y0=Math.min(y,y0);y1=Math.max(y,y1);}
   return new double[]{sx/pts.size(),sy/pts.size(),x1-x0,y1-y0};
  }
 }
}
