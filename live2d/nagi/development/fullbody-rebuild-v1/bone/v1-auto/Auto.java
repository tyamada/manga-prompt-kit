package fresh;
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
public class Auto {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("../v1/NagiBoneMeshV1.cmo3"),false);
  var src=CModelSource.Companion.a(file("../../rigs/v1/Bone/NagiBoneV1.cmo3"),false);
  var rows=Files.readAllLines(file("inputs.csv").toPath());
  var ids=rows.get(0).split(",");
  var map=Files.readAllLines(file("../v1/meshes.csv").toPath());
  List<Piece> pieces=new ArrayList<>();
  for(String line:map.subList(1,map.size()))pieces.add(new Piece(m,line.split(",",-1)));
  for(int t=0;t<567;t++){
   var r=rows.get(t+1).split(",");
   Map<String,Float> p=new HashMap<>();
   for(int i=0;i<ids.length;i++)p.put(ids[i],Float.valueOf(r[i]));
   for(var par:src.getAllParameters())if(par.getId().toString().equals("ParamBoneFrame"))par.setDefaultValue(p.get(par.getId().toString()));
   var model=src.createModelInstance(RenderType.NORMAL);
   cur=new HashMap<>();
   for(var a:model.getAllDeformers())if(a instanceof com.live2d.cubism.doc.model.deformer.rotation.CRotationDeformer d){
    var f=d.getCalculatedForm();cur.put(a.getId().toString(),new V(320+(f.getOriginX()-1024)/S,981+(f.getOriginY()-3900)/S));
   }
   if(t==0)rest=cur;
   for(var a:pieces)a.key(t,p,model);
   model.dispose();
  }
  var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
  for(var a:pieces)a.finish(m,guid);
  m.setup();
  if(!m.saveModel(file("NagiBoneAutoV1.cmo3"),false))throw new IOException();
  System.out.println("PASS saved");

 }
 static final double S=3718./930;
 record V(double x,double y){
  V plus(V q){return new V(x+q.x,y+q.y);}
  V sub(V q){return new V(x-q.x,y-q.y);}
  V mul(double k){return new V(x*k,y*k);}
  V blend(V q,double k){return plus(q.sub(this).mul(Math.max(0,Math.min(1,k))));}
  double len(){return Math.hypot(x,y);}
 }
 static Map<String,V> rest,cur;
 static V delta(String k){return cur.get(k).sub(rest.get(k));}
 static V along(V v,String a,String b,double min){
  V u=rest.get(b).sub(rest.get(a)),w=cur.get(b).sub(cur.get(a)),q=v.sub(rest.get(a));
  double len=u.len(),z=w.len(),s=(q.x*u.x+q.y*u.y)/len,d=(q.x*u.y-q.y*u.x)/len;
  return cur.get(a).plus(w.mul(s*Math.max(min,z/len)/z)).plus(new V(w.y,-w.x).mul(d/z));
 }
 static double fraction(float x,double start,double end){return Math.max(0,Math.min(1,(x-start)/(end-start)));}
 static class Piece{
  String id,kind,target,control,side; CArtMeshSource d;float[] xy;
  int order;boolean face,arm;List<Integer> times=new ArrayList<>();List<float[]> coords=new ArrayList<>();List<Float> opacity=new ArrayList<>();
  Piece(CModelSource m,String[] r){
   id=r[0];kind=r[1];target=r[2];control=r[3];side=id.endsWith("_R")?"R":"L";
   order=Integer.parseInt(r[5]);d=(CArtMeshSource)m.getArtMeshSource(new CDrawableId(id));
   xy=d.getPositions();
   face=id.contains("Hair")||id.matches("Under_(Back|SideBack|TempleBang)_.*")||order>=534&&order<=573||order>=412&&order<=417;
   arm=order>=346&&order<=397||order>=475&&order<=520||order>=574;
  }
  float alpha(Map<String,Float> p){
   if(control.isEmpty())return 1;
   float x=p.get(control);
   if(kind.equals("fill"))return x;
   double a=control.contains("Eye")?1-fraction(x,.18,.24):control.contains("Mouth")?fraction(x,.25,.35):Math.abs(x);
   if(id.startsWith("Swap_Dorsal")&&x>0||id.startsWith("Swap_Palm")&&x<0)return 0;
   return (float)(kind.equals("original")?1-a:a);
  }
  V warp(V q,Map<String,Float> p){
   if(face){
    V eye=delta("JeyeR").blend(delta("JeyeL"),(q.x-301)/44);
    V mid=eye.blend(delta("Jmouth"),(q.y-151)/32);
    V head=delta("Jhead"),top=delta("Jcrown");
    V offset=top.blend(mid,(q.y-55)/87).blend(delta("Jchin"),(q.y-183)/23);
    offset=offset.blend(head,(Math.abs(q.x-323)-33)/48).blend(head,(q.y-205)/90);
    if(id.equals("Nose"))offset=offset.blend(delta("Jnose"),.08);
    if(id.contains("Lip")||order>=570&&order<=573){
     double scale=kind.equals("swap")?.18+.82*p.get("ParamMouthOpenY"):1;
     return new V(q.x,183+(q.y-183)*scale).plus(delta("Jmouth"));
    }
    if(id.matches("(Iris|LidFold|Sclera|Glint|LashUpper|LashLower|Swap_ClosedLid)_[RL]")){
     double scale=kind.equals("swap")?1:.25+.75*p.get("ParamEye"+side+"Open");
     q=new V(q.x,149+(q.y-149)*scale);
    }
    return q.plus(offset);
   }
   String a="Jshoulder"+side,b="Jelbow"+side,c="Jwrist"+side,e="JmiddleTip"+side;
   V upper=along(q,a,b,.6),lower=along(q,b,c,.1),hand=along(q,c,e,.45);
   if(id.contains("Finger")||id.contains("HandBack")||id.contains("Wrist")||id.startsWith("Swap_")){
    if(id.startsWith("Swap_Palm")){
     V axis=cur.get(e).sub(cur.get(c)),across=new V(axis.y,-axis.x).mul(1/axis.len()),rel=hand.sub(cur.get(c));
     return hand.plus(across.mul(.25*(rel.x*across.x+rel.y*across.y)));
    }
    return hand;
   }
   if(id.contains("Elbow")){
    V center=cur.get(b),u=upper.sub(center),v=lower.sub(center);
    double reach=p.get("ParamFillSleeve"+side);
    return center.plus(u.mul(.82).plus(v.mul(.26)).mul(1+reach*.21));
   }
   if(id.contains("Cuff")||id.contains("Forearm"))return lower;
   return upper;
  }
  void key(int t,Map<String,Float> p,CModel model){
   float a=alpha(p);
   if(!face&&!arm){
    if(control.isEmpty())return;
    if(times.size()>1&&a==opacity.get(opacity.size()-1)&&a==opacity.get(opacity.size()-2)){
     times.set(times.size()-1,t);return;
    }
   }else{
    boolean moving=face?(t>=198&&t<=278||t>=287&&t<=389||t>=398&&t<=566||t>=15&&t<=96||t>=105&&t<=189):t>=15&&t<=389;
    if(!moving&&t!=0&&t!=566&&t!=390&&t!=397&&t!=14)return;
    if(!face&&t>390&&t!=566)return;

   }
   times.add(t);opacity.add(a);
   float[] pos=d.getDefaultKeyForm().getPositions().clone();
   if((face||arm)&&((t>15&&t<96)||(t>105&&t<189)||(t>198&&t<278)||(t>287&&t<389)||(t>398&&t<494)||(t>504&&t<566))){
    var def=model.getDeformer(new CDeformerId(target));
    for(int i=0;i<xy.length;i+=2){
     V v=warp(new V(320+(xy[i]-1024)/S,981+(xy[i+1]-3900)/S),p);
     var u=def.transformCanvasToLocal(new GVector2((float)(1024+(v.x-320)*S),(float)(3900+(v.y-981)*S)),new GVector2(),0);
     pos[i]=u.getX();pos[i+1]=u.getY();
    }
   }
   coords.add(pos);
  }
  void finish(CModelSource m,CParameterGuid guid)throws Exception{
   if(times.isEmpty())return;
   var ids=new ArrayList<CFormGuid>();float[] keys=new float[times.size()];
   d.getKeyforms().clear();
   for(int i=0;i<keys.length;i++){
    keys[i]=times.get(i);
    var f=new CArtMeshForm(d,order,opacity.get(i),coords.get(i),CoordType.Companion.b());
    f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());
   }
   var grid=d.getKeyformGridSource();
   grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
  }
 }
}
