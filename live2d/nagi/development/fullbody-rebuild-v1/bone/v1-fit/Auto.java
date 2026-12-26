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
  var m=CModelSource.Companion.a(new File("NagiBoneMeshV1.cmo3"),false);
  var src=CModelSource.Companion.a(new File("NagiBoneV1.cmo3"),false);
  var rows=Files.readAllLines(file("inputs.csv").toPath());
  var ids=rows.get(0).split(",");
  var map=Files.readAllLines(file("meshes.csv").toPath());
  List<Piece> pieces=new ArrayList<>();
  for(String line:map.subList(1,map.size()))pieces.add(new Piece(m,line.split(",",-1)));
  for(String line:Files.readAllLines(file("../../review/bone-v1-auto/anchors.csv").toPath()).subList(1,15877)){
   String[] a=line.split(",",-1);
   if(a[11].isEmpty()||!a[1].equals("turn-v3"))continue;
   int t=Integer.parseInt(a[0]);
   corrections.computeIfAbsent(a[4],k->new HashMap<>()).put(t,new V(Double.parseDouble(a[11])-Double.parseDouble(a[9]),Double.parseDouble(a[12])-Double.parseDouble(a[10])));
  }
  for(int t=0;t<567;t++){
   frame=t;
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
 static int frame;
 static Map<String,Map<Integer,V>> corrections=new HashMap<>();
 static V adjust(String key){
  V sum=new V(0,0);double w=0;
  var map=corrections.get(key);
  if(map==null)return sum;
  for(int j=-6;j<=6;j++){
   V d=map.get(frame+j);if(d==null)continue;
   double a=Math.exp(-j*j/6.5);w+=a;sum=sum.plus(d.mul(a));
  }
  return sum.mul(.78/(w+1.8));
 }
 static double cap(double x){return Math.max(0,Math.min(1,x));}
 static V rotate(V v,V center,double rad){
  V d=v.sub(center);return center.plus(new V(d.x*Math.cos(rad)-d.y*Math.sin(rad),d.x*Math.sin(rad)+d.y*Math.cos(rad)));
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
   if(id.equals("Under_Profile"))order=534;
   face=id.contains("Hair")||id.matches("Under_(Back|SideBack|TempleBang)_.*")||order>=534&&order<=573||order>=412&&order<=417;
   arm=id.contains("Pleat")||order>=346&&order<=397||order>=475&&order<=520||order>=574;
  }
  float alpha(Map<String,Float> p){
   if(id.equals("Under_Profile"))return (float)cap(Math.max(Math.max(Math.abs(delta("Jnose").x)/9,delta("Jcrown").y/15),p.get("ParamMouthOpenY")*4));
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
    double bow=cap(delta("Jcrown").y/67),turn=cap(Math.abs(delta("Jnose").x)/39);
    double open=p.get("ParamMouthOpenY");
    if(id.contains("Back")||id.contains("LongSide")){
     double fall=cap((q.y-190)/198);
     double dx=(q.x-323)*(id.contains("LongSide")?.48*fall:(.08-.36*fall)*fall);
     offset=offset.plus(new V(dx*bow,-52*bow*fall));
    }
    if(id.equals("Chin")||id.equals("JawLine")||id.equals("Face")){
     offset=offset.plus(new V(0,8*bow*cap((q.y-162)/35)));
    }
    if(id.equals("Under_Profile")){
     double v=(q.y-147)/15;
     double x=(q.x-323)*(.98-.44*v);
     return new V(323+x,136+(57+5*bow)*v).plus(eye.blend(delta("Jmouth"),v));
    }
    if(id.equals("Nose"))return q.plus(delta("Jnose")).plus(new V(-1.6*open,0));
    if(id.startsWith("Ear_"))offset=offset.blend(delta("Jear"+side),.84);
    if(id.contains("Bang")||id.contains("Temple")||id.contains("ShortSide")){
     double fringe=cap((q.y-75)/80);
     offset=offset.plus(new V(-.055*delta("Jnose").x*fringe,21*bow*fringe));
    }
    if(id.startsWith("Brow")||id.startsWith("Under_Brow"))offset=offset.plus(adjust("eye."+side)).plus(new V(0,15*bow));
    if(id.contains("Lip")||order>=570&&order<=573){
     double scale=kind.equals("swap")?.20+.80*open:1;
     return new V(q.x,183+(q.y-183)*scale).plus(delta("Jmouth")).plus(adjust("mouth")).plus(new V(-2*open,open));
    }
    if(id.matches("(Under_Iris|Under_Sclera|Iris|LidFold|Sclera|Glint|LashUpper|LashLower|Swap_ClosedLid)_[RL]")){
     double scale=kind.equals("swap")?1:.25+.75*p.get("ParamEye"+side+"Open");
     if(kind.equals("swap"))scale=.68;
     q=new V(q.x,149+(q.y-149)*scale).plus(adjust("eye."+side)).plus(new V(-1.7*open,17*bow-1.9*open));
    }
    return q.plus(offset);
   }
   String a="Jshoulder"+side,b="Jelbow"+side,c="Jwrist"+side,e="JmiddleTip"+side;
   V upper=along(q,a,b,.6),lower=along(q,b,c,.1),hand=along(q,c,e,.45);
   double bow=cap(delta("Jcrown").y/67);
   double sway=frame>=287&&frame<=389?delta("Jhead").x:0;
   double depth=cap((114-cur.get(b).sub(cur.get(c)).len())/92);
   double weight=cap(Math.abs(sway)/10);
   double inward=side.equals("R")?1:-1;
   V drift=new V(inward*weight*(side.equals("R")?4.8:3.1),-weight*2);
   if(id.contains("Cuff")&&weight>0){
    drift=drift.plus(new V(-inward*weight*4*cap((q.y-503)/20),0));
   }
   if(id.contains("Pleat")){
    double f=cap((q.y-407)/173);
    return q.plus(delta("Jskirt"+(q.x<320?"R":"L"))).plus(new V(.20*sway*f,-.22*sway*(q.x-320)/80*f));
   }
   if(id.contains("Shoulder"))return upper.plus(new V((side.equals("R")?1:-1)*bow*4,bow*12));
   if(id.contains("UpperSleeve"))return upper.plus(new V((side.equals("R")?1:-1)*bow*4,bow*12).mul(cap((366-q.y)/84)));
   if(id.contains("Finger")||id.contains("HandBack")||id.contains("Wrist")||id.startsWith("Swap_")){
    if(id.startsWith("Swap_Palm")){
     V axis=cur.get(e).sub(cur.get(c)),across=new V(axis.y,-axis.x).mul(1/axis.len()),rel=hand.sub(cur.get(c));
     V palm=hand.plus(across.mul(.30*(rel.x*across.x+rel.y*across.y)));
     if(side.equals("R")){
      double explain=frame>=105&&frame<=189?cap((77-axis.len())/42):0;
      double wave=frame>=15&&frame<=96?cap((rest.get(c).y-cur.get(c).y)/210):0;
      palm=rotate(palm,cur.get(c),.20*wave+.22*explain);
      for(String digit:new String[]{"thumb","index","middle","ring","little"})if(id.contains("_"+digit+"_")){
       V start=new V(digit.equals("thumb")?187:202,digit.equals("thumb")?552:568);
       V pivot=along(start,c,e,.45);
       V r=pivot.sub(cur.get(c));
       pivot=rotate(pivot.plus(across.mul(.30*(r.x*across.x+r.y*across.y))),cur.get(c),.20*wave+.22*explain);
       double spread=switch(digit){case "thumb"->.75;case "index"->.22;case "ring"->-.09;case "little"->-.32;default->0;};
       if(digit.equals("thumb")){
        double mix=cap(explain+wave*.75);
        if(mix>0){
         V base=pivot.plus(cur.get("JpalmR").sub(pivot).mul(.34));
         V dst=cur.get("JthumbTipR").sub(base);
         V v=new V(dst.y,-dst.x).mul((q.x-186)*1.15/dst.len());
         V tip=base.plus(dst.mul((q.y-551)/24)).plus(v);
         return palm.blend(tip,mix);
        }
        return palm;
       }
       return rotate(palm,pivot,spread*wave);
      }
     }
     return palm;
    }
    return hand.plus(drift).plus(new V(0,-weight*4*cap((q.y-520)/70))).plus(new V((side.equals("R")?1:-1)*bow*cap((q.y-518)/80)*8,-bow*cap((q.y-518)/80)*7));
   }
   if(id.contains("Elbow")){
    V center=cur.get(b),u=upper.sub(center),v=lower.sub(center);
    double reach=p.get("ParamFillSleeve"+side);
    double flex=cap((rest.get(c).y-cur.get(c).y)/115);
    V bend=u.mul(.95).plus(v.mul(.10)).mul(1+reach*.12);
    V local=u;
    double radius=local.len();
    V round=local.mul(1.18/Math.sqrt(1+.55*Math.pow(radius/24,2)));
    return center.plus(bend.blend(round,.72*flex)).plus(new V(inward*weight*2,0));
   }
   if(id.contains("Cuff")||id.contains("Forearm")){
    V axis=cur.get(c).sub(cur.get(b)),normal=new V(axis.y,-axis.x).mul(1/axis.len());
    V d=lower.sub(cur.get(c));
    double cross=d.x*normal.x+d.y*normal.y;
    double u=cap((q.y-390)/130);
    double twist=cur.get("JindexMCP"+side).sub(cur.get("JlittleMCP"+side)).x;
    double swell=depth*(.22+.16*Math.sin(Math.PI*u));
    V out=lower.plus(normal.mul(swell*cross+.14*twist*depth*Math.sin(Math.PI*u))).plus(drift.mul(u)).plus(new V(inward*weight*2*(1-u),0));
    if(id.contains("Cuff")){
     double k=(d.x*axis.x+d.y*axis.y)/axis.len();
     out=out.plus(axis.mul(depth*(1.6*k/axis.len()-1/axis.len())));
    }else out=out.plus(axis.mul((.3-u)*depth*.32-.075*(1-u)*cap((rest.get(c).y-cur.get(c).y)/160)));
    return out;
   }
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
     if(id.equals("Face")||id.equals("Under_Face")||id.startsWith("Under_Edge_Forearm")){
      var pt=def.transformLocalToCanvas(new GVector2(pos[i],pos[i+1]),new GVector2(),0);
      double mix=id.contains("Forearm")?.10:.07*cap(Math.abs(delta("Jnose").x)/38)+.09*cap(delta("Jcrown").y/68);
      v=v.blend(new V(320+(pt.getX()-1024)/S,981+(pt.getY()-3900)/S),mix);
     }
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
