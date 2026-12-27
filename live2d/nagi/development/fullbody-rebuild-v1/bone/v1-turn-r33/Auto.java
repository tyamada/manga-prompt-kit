package fresh;import com.live2d.cubism.doc.model.deformer.rotation.*;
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
  learn();readHair();
  readEyes();readFace();
  var m=CModelSource.Companion.a(new File("NagiBoneMeshV1.cmo3"),false);
  var src=CModelSource.Companion.a(new File("NagiBoneV1.cmo3"),false);
  for(String row:Files.readAllLines(file("fit.csv").toPath()).subList(1,98)){
   var f=row.split(",");
   for(int k=0;k<3;k++)corrections.computeIfAbsent("align"+k,key->new HashMap<>()).put(Integer.parseInt(f[0]),new V(Double.parseDouble(f[1+k*2]),Double.parseDouble(f[2+k*2])));
  }
  Map<String,V> edges=new HashMap<>();
  for(String line:Files.readAllLines(file("../v1-turn-r5/boundary.csv").toPath())){
   var r=line.split(",",-1);
   if(!Set.of("120","128","135","142").contains(r[2])||r[3].isBlank()||r[4].isBlank())continue;
   String key=r[0]+"."+r[2];V edge=new V(Double.parseDouble(r[3]),Double.parseDouble(r[4]));
   if(r[1].equals("art"))edges.put(key,edge);
   else if(edges.containsKey(key)){
    V diff=edges.get(key).sub(edge);
    corrections.computeIfAbsent("align"+r[2],k->new HashMap<>()).put(Integer.parseInt(r[0]),new V(Math.max(-4,Math.min(4,diff.x)),Math.max(-4,Math.min(4,diff.y))));
   }
  }
  for(var line:Files.readAllLines(file("residual.csv").toPath()).subList(1,98)){
   String[] r=line.split(",");
   for(int i=0;i<3;i++)corrections.computeIfAbsent("align"+(10+i),key->new HashMap<>()).put(Integer.parseInt(r[0]),new V(Double.parseDouble(r[1+2*i]),Double.parseDouble(r[2+2*i])));
  }
  var rows=Files.readAllLines(file("../v1-fit/inputs.csv").toPath());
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
  try(var out=new PrintWriter(file("pivots.csv"))){out.println("mesh,deformer,parent,keys,peakDegrees,travelLocal");for(var a:pieces){a.bindHair(m,guid,out);a.finish(m,guid);}}
  m.setup();
  if(!m.saveModel(file("NagiBoneAutoV1.cmo3"),false))throw new IOException();
  System.out.println("PASS saved");
  var test=m.createModelInstance(RenderType.NORMAL);var ps=test.getParameterSet();
  for(int t:new int[]{421,470,445,462,492,493,481}){
   ps.setValue(new CParameterId("ParamBoneFrame"),t);
   var im=m.getRenderedImage(1024,2048,ps,new CColor(.956f,.964f,.98f,1),z->kotlin.Unit.INSTANCE);
   ImageIO.write(im.getJBufferedImage().getSubimage(272,74,480,600),"png",new File("p"+t+".png"));
  }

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
 static double[][][] eyes=new double[495][2][4];
 static double[][][] faceRef=new double[495][4][4];
 static void readFace()throws Exception{
  var rows=Files.readAllLines(file("../v1-turn-r10/face-art/frames.csv").toPath());
  var h=Arrays.asList(rows.get(0).split(","));
  String[] labels={"x","width","height","y"};
  for(int t=398;t<=494;t++)for(int part=0;part<4;part++){
   double n=0;
   for(int i=1+part;i<rows.size();i+=4){
    var row=rows.get(i).split(",",-1);if(!row[3].equals("0"))continue;
    double d=398+Integer.parseInt(row[0])-t,k=Math.exp(-d*d/13.);
    for(int j=0;j<4;j++)faceRef[t][part][j]+=k*Double.parseDouble(row[h.indexOf(labels[j])]);
    n+=k;
   }
   for(int j=0;j<4;j++)faceRef[t][part][j]/=n;
  }
 }
 static void readEyes()throws Exception{
  var rows=Files.readAllLines(file("../v1-turn-r9/eye-art/frames.csv").toPath());
  var h=Arrays.asList(rows.get(0).split(","));
  String[] labels={"pupilX","upperSpan","lowerSpan","lineGap"};
  for(int t=398;t<=494;t++)for(int side=0;side<2;side++){
   double n=0;
   for(int i=1+side;i<rows.size();i+=2){
    var row=rows.get(i).split(",",-1);if(!row[3].equals("0"))continue;
    double d=398+Integer.parseInt(row[0])-t;
    double k=Math.exp(-d*d/11.);
    for(int j=0;j<4;j++)eyes[t][side][j]+=k*Double.parseDouble(row[h.indexOf(labels[j])]);
    n+=k;
   }
   for(int j=0;j<4;j++)eyes[t][side][j]/=n;
  }
 }
 static double[][] bias=new double[495][9];
 static void learn()throws Exception{
  var lines=Files.readAllLines(file("../v1-turn-r8/contours/all.csv").toPath());
  var h=Arrays.asList(lines.get(0).split(","));
  String[] labels={"dx","cheekL","cheekR","outerL","outerR","innerL","innerR","widthL","widthR"};
  for(int t=398;t<=494;t++){
   double n=0;
   for(String line:lines.subList(1,98)){
    var row=line.split(",",-1);if(!row[3].equals("0"))continue;
    double d=Integer.parseInt(row[0])-t,k=Math.exp(-d*d/15.);
    for(int z=0;z<labels.length;z++)bias[t][z]-=k*Double.parseDouble(row[h.indexOf(labels[z])]);
    n+=k;
   }
   for(int z=0;z<labels.length;z++)bias[t][z]/=n;
  }
 }
 static double contour(double x,double y){
  if(y<=101||y>=150)return 0;
  V high=guide(120).blend(guide(128),Piece.smooth((y-120)/8));
  V low=guide(135).blend(guide(142),Piece.smooth((y-135)/7));
  V offset=high.blend(low,Piece.smooth((y-128)/7));
  double horizontal=offset.x+(offset.y-offset.x)*Piece.smooth((x+12)/24);
  return horizontal*Piece.smooth((y-101)/17)*Piece.smooth((150-y)/10)*Piece.smooth(Math.abs(x)/13);
 }
 static V guide(int k){
  var m=corrections.get("align"+k);
  V sum=new V(0,0);double n=0;
  for(int j=-8;j<=8;j++){
   V d=m.get(frame+j);if(d==null)continue;
   double a=Math.exp(-j*j/14.);n+=a;sum=sum.plus(d.mul(a));
  }
  return sum.mul(1/n);
 }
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
 static double[][][] hairFit=new double[495][9][4];
 static double[][] edge21=new double[495][16];
 static double[][] edge20=new double[495][16];
 static double[][] outlineFit=new double[495][16];
 static double[][][] detail=new double[495][5][4];
 static void readHair()throws Exception{
  for(String row:Files.readAllLines(file("edge21.csv").toPath()).subList(1,98)){
   var v=row.split(",");var p=edge21[398+Integer.parseInt(v[0])];
   for(int j=0;j<16;j++)p[j]=Double.parseDouble(v[j+1]);
  }
  for(String row:Files.readAllLines(file("edge20.csv").toPath()).subList(1,98)){
   var v=row.split(",");var p=edge20[398+Integer.parseInt(v[0])];
   for(int j=0;j<16;j++)p[j]=Double.parseDouble(v[j+1]);
  }
  for(String row:Files.readAllLines(file("shape.csv").toPath()).subList(1,98)){
   var v=row.split(",");var p=outlineFit[398+Integer.parseInt(v[0])];
   for(int j=0;j<16;j++)p[j]=Double.parseDouble(v[j+1]);
  }
  for(String row:Files.readAllLines(file("detail.csv").toPath()).subList(1,486)){
   var v=row.split(",");var p=detail[398+Integer.parseInt(v[0])][List.of("shortL","shortR","front","backL","backR").indexOf(v[1])];
   for(int j=0;j<4;j++)p[j]=Double.parseDouble(v[j+2]);
  }
  var parts=List.of("shortL","shortR","longL","longR","front","backL","backR","mantleL","mantleR");
  for(String row:Files.readAllLines(file("guides.csv").toPath()).subList(1,874)){
   var v=row.split(",");
   var p=hairFit[398+Integer.parseInt(v[0])][parts.indexOf(v[1])];
   for(int j=0;j<4;j++)p[j]=Double.parseDouble(v[j+2]);
  }
 }

 static class Piece{
  String id,kind,target,control,side; CArtMeshSource d;float[] xy;
  int order;boolean face,arm,extra;List<Integer> times=new ArrayList<>();List<float[]> coords=new ArrayList<>();List<Float> opacity=new ArrayList<>();
  Piece(CModelSource m,String[] r){
   id=r[0];kind=r[1];target=r[2];control=r[3];side=id.endsWith("_R")?"R":"L";
   order=Integer.parseInt(r[5]);d=(CArtMeshSource)m.getArtMeshSource(new CDrawableId(id));
   xy=d.getPositions();id=id.replace("BrowInk_","Brow_");
   if(id.equals("Under_Profile"))order=534;
   face=kind.equals("turncap")||kind.equals("turnbase")||id.contains("Hair")||id.matches("Under_(Back|SideBack|TempleBang)_.*")||order>=534&&order<=573||order>=412&&order<=417;
   arm=id.contains("Pleat")||order>=346&&order<=397||order>=475&&order<=520||order>=574;
   extra=id.matches("Under_(EarBowl|EarHairline|TempleSkin|BangBridge|ShortReverse|LongBehindEar|SideSleeve|WispSleeve)_.*");
   if(extra)face=true;
   id=id.replace("ShortRoot","ShortSide").replace("ShortEar","ShortSide").replace("BangTemple","BangOuter").replaceAll("BangFine_[RL]","BangLong_C").replace("LongRoot","LongSide").replace("LongFork","LongSide").replace("SideBackLow","SideBack").replace("BackWispLow","BackWisp").replace("CrownTop","Crown");
   if(extra){
    if(id.contains("ShortReverse"))id="Under_Edge_Hair_ShortSide_"+side;
    if(id.contains("LongBehind"))id="Under_Edge_Hair_LongSide_"+side;
    if(id.contains("Sleeve"))id="Under_Edge_Hair_BackWisp_"+side;
    if(id.contains("EarBowl"))id="Ear_"+side;
   }
  }
  float alpha(Map<String,Float> p){
   if(id.startsWith("Under_TempleBang")&&frame>398&&frame<494)return (float)Math.max(p.get(control),smooth(split(frame)/.55));
   if(kind.equals("turncap"))return frame>398&&frame<494?1:0;
   if(kind.equals("turnbase")&&frame>398&&frame<494&&Math.min(frame-398,494-frame)<=4)return (float)smooth((5-Math.min(frame-398,494-frame))/4.);
   if(id.equals("Ear_R")&&!extra&&frame>398&&frame<414)return (float)Math.max(smooth(1-Math.abs(frame-407)/6.),1-smooth(-delta("Jnose").x/30));
   if(kind.equals("turnbase"))return frame>398&&frame<494?(float)Math.max(smooth((delta("Jnose").x-16)/16),smooth(1-Math.abs(frame-445)/6.)):0;
   if(kind.equals("turnink"))return frame>398&&frame<494?1:0;
   if(id.startsWith("Brow_")&&frame>398&&frame<494)return 0;
   if(extra){
    if(frame<=398||frame>=494)return 0;
    double near=smooth(((side.equals("R")?1:-1)*delta("Jnose").x-6)/28);
    if(id.startsWith("Ear_")||id.contains("Hairline")||id.contains("TempleSkin"))return (float)(near*ease());
    return (float)(ease()*smooth(Math.abs(delta("Jnose").x)/21));
   }
   if(frame>398&&frame<494){
    if(frame>=487&&(id.startsWith("Under_Edge_Hair_Crown")||id.startsWith("Under_Edge_Hair_Back")||id.startsWith("Under_Edge_Hair_SideBack")))
     return (float)Math.max(p.get(control),Math.min(1,(494-frame)*.43));
    if(id.startsWith("Under_Edge_Hair_Bang")){
     double cover=id.contains("Needle")?.93:1;
     return (float)(cover*cap(Math.min(frame-398,494-frame)*.50));
    }
    if(id.equals("Hair_BangNeedle_R"))return (float)(1-.68*smooth((delta("Jnose").x/39-.36)/.43));
    if(id.equals("JawLine"))return (float)(1-.91*ease());
    if(id.equals("Under_Face")||id.startsWith("Under_Iris")||id.startsWith("Under_Brow")||id.startsWith("Under_Sclera"))return 0;
    if(id.startsWith("Under_Edge_Hair_Bang")||id.startsWith("Under_Edge_Hair_Crown"))return (float)Math.max(p.get(control),ease());
    if(id.equals("LidFold_R")||id.equals("LidFold_L"))return (float)(1-.65*ease());
    if(id.equals("Under_Profile")&&frame>=489)return frame==493?.73f:frame==492?.91f:1f;
    if(id.equals("Under_Profile"))return (float)cap(Math.max(ease(),Math.abs(delta("Jnose").x)/9));
    if(id.startsWith("Ear_"))return (float)(1-smooth((side.equals("R")?-1:1)*delta("Jnose").x/30));
   }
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
  // The outer temple lock peels away from the back curtain on each turn.
  V cheekLock(V v,int i,int t){
   String n=d.getId().toString();
   boolean temple=n.contains("Hair_Temple"),ear=n.contains("ShortEar");
   if(!(temple||ear||n.contains("ShortSide")||n.contains("ShortReverse")))return v;
   boolean right=n.endsWith("_L");
   double f=t-398,sg=right?1:-1;
   double turn=right?smooth((f-11)/8)*smooth((36-f)/8):smooth((f-61)/8)*smooth((83-f)/7);
   double h=930+(xy[i+1]-3900)/S,x=sg*(xy[i]-1024)/S;
   double a=turn*smooth((h-(right?54:62))/(right?28:25));
   if(a==0)return v;
   double u=smooth((h-92)/31),end=smooth((h-107)/17);
   double y= h, r;
   // Solid underlay forms a continuous cheek-side point, with the ink tucked into its base.
   if(n.contains("ShortReverse")){
    double z=smooth((h-98)/22),tip=smooth((h-105)/15);
    double center=right?44.55:39.9;
    double w=(right?.53:.63)*(1-.85*tip);
    r=(right?16.16:12.95)+(x-center)*w+(right?1.8:1.1)*smooth((95-h)/17)
      -(right?3.90:5.97)*z-(right?3.64:5.16)*tip;
    if(right)r+=4.25*smooth((91-h)/12);
    y=h+(right?3.85:1.25)*smooth((h-89)/29)-(right?13.2:6.2)*smooth((96-h)/17);
   }else if(temple){
    double tip=smooth((h-98)/23);
    r=(right?17.1:14.3)+2.3*smooth((91-h)/23)+(x-(right?43:39.3))*(right?.55:.65)*(1-.53*tip)+1.0*tip;
    y=h-(right?11:12)*smooth((h-90)/34);
   }else if(ear){
    r=(right?19.05:18.91)+3.4*smooth((99-h)/26)+(x-(right?46:42.5))*(right?1.06:1.21)-4.1*end;
    r+=right?.72*smooth((h-99)/7)-.37*smooth((h-90)/4)*smooth((103-h)/4):.94*smooth((h-87)/7)*smooth((107-h)/7)*smooth((x-42)/3)+.24*smooth((h-105)/6);
    y=h+4*u;
   }else{
    r=(right?16.01:12.88)+3.65*smooth((98-h)/26)+.16*u-(right?4.52:3.9)*end
      +(x-(right?43:39.25))*(right?1.79:2.35)*(1-.74*end);
    r-=(right?1.32:1.26)*smooth((h-65)/21)*smooth((107-h)/11);
    y=h+(right?14.4:15.7)*smooth((h-87)/34);
   }
   double[] keys=right?new double[]{11,31,15,23.5,17,18.9,20,14.36,23,13.17,26,14.06,29,15.25,32,19.13,35,30.35,36,31}:new double[]{61,24,64,21.36,67,11.69,70,9.03,72,8.44,75,9.33,78,11.99,80,18.69,83,25.91};
   for(int j=2;j<keys.length;j+=2)if(f<=keys[j]){
    double z=(f-keys[j-2])/(keys[j]-keys[j-2]);
    r+=(keys[j-1]*(1-z)+keys[j+1]*z-(right?13.17:8.44))*(right?.93:.89);
    break;
   }
   return v.blend(new V(320+sg*r,51+y),a);
  }
  double split(int t){
   double f=t-398;
   return side.equals("R")?smooth((f-2)/13.)*smooth((45-f)/13.):smooth((f-56)/10.)*smooth((89-f)/10.);
  }
  V separate(V v,int i,int t){
   double amount=split(t); if(amount==0)return v;
   double sign=side.equals("R")?-1:1, y=v.y-51, left=sign<0?1:0;
   String layer=d.getId().toString();
   if(id.startsWith("Under_TempleBang")){
    double x=sign*(xy[i]-1024)/S,h=930+(xy[i+1]-3900)/S;
    double center=left==1?41-.052*(h-68):45-.030*(h-68);
    double level=40+(h-40)*(left==1?1.01:1.086);
    double peak=left==1?76.98:73.35;
    double radius=peak-(left==1?.00395:.00345)*Math.pow(level-89,2);
    double f=t-398;
    // Let the lock follow the turning head before it reaches its full arc.
    double follow=left==1?3.55*smooth((21-f)/8)+2.55*smooth((f-28)/6):3.13*smooth((70-f)/5)+2.85*smooth((f-75)/5);
    radius-=follow+(left==1?5.2:3.0)*smooth((85-level)/26);
    double w=left==1?.43:.385-.14*smooth((level-103)/16);
    return v.blend(new V(320+sign*(radius+w*(x-center)),51+level),amount);
   }
   double cut=0;
   if(layer.matches("Hair_BackWisp_[RL]"))cut=(left==1?5.7:4.95)*smooth((y-58)/29)*smooth((156-y)/33)+3.25*smooth((y-97)/17)*smooth((145-y)/28);
   if(layer.matches("Under_Edge_Hair_SideBack_[RL]"))cut=1.25*smooth((y-88)/22)*smooth((145-y)/24);
   if(layer.contains("ShortEar")||layer.contains("ShortSide")||layer.contains("ShortReverse"))cut=(left==1?4.35:5.15)*smooth((y-84)/25)*smooth((137-y)/19);
   if(layer.contains("LongBehindEar"))cut=3.35*smooth((y-78)/18)*smooth((136-y)/23);
   return v.plus(new V(-sign*amount*cut,0));
  }
  boolean throat(){return id.equals("ChinShadow")||id.equals("Neck")||id.equals("Under_Neck");}
  static double smooth(double k){k=cap(k);return k*k*(3-2*k);}
  static double ease(){return smooth(Math.min(frame-398,494-frame)/5.);}
  boolean feature(){return id.matches("Brow_[RL]|Nose|LipUpper|LipLower");}
  V refine(V q,V v){
   int i=side.equals("R")?0:1;
   double sg=i==0?-1:1,x=q.x-320,y=q.y-51;
   double f=smooth(Math.min(frame-398,494-frame)/5.);
   var h=hairFit[frame];
   String part=d.getId().toString();
   double dx=0,dy=0;
   if(part.contains("TempleSkin")){dx=.87*h[i][0];dy=-10*smooth((y-74)/41)*smooth(-sg*h[i][0]/10);}else if(id.contains("ShortSide")||id.contains("Hair_Temple")){
    var a=h[i];double tip=smooth((y-103)/18);
    double c=i==0?-41:45;
    double follow=smooth((y-52)/52)*(.43+.57*smooth((c*sg+8-sg*x)/14));
    dx=follow*(.87*a[0]+.42*tip*(a[3]-a[0])+.029*a[1]*(x-c));
    dy=.84*a[2]*smooth((y-70)/49); if(part.contains("ShortReverse")){double pull=smooth(-sg*a[0]/12);dx=.56*a[0]+.49*pull*(x-(i==0?-40:44));dy*=.8;}
   }else if(id.contains("BangLong_C")){
    var a=h[4];double tip=smooth((y-82)/17);
    dx=smooth((y-36)/46)*(.68*a[0]+.42*tip*(a[3]-a[0])+.046*a[1]*(x-4.5)*(1-tip));
    dy=.50*a[2]*smooth((y-63)/37);
   }else if(part.contains("BangTemple")||part.contains("BangBridge")){
    dx=.34*h[i][0]*smooth((y-29)/54);
   }else if(id.contains("Back")&&id.contains("Hair")){
    double lower=smooth((y-179)/76);
    dx=smooth((Math.abs(x)-39)/32)*(.62*smooth((y-65)/75)*(1-lower)*h[7+i][0]+.96*lower*h[5+i][0]*smooth((408-y)/79));
   }else if(id.contains("LongSide")){
    var a=h[2+i];
    double reach=smooth((y-147)/65)*smooth((302-y)/47);
    double c=i==0?-46:52;
    double b=sg*(x-c);
    double thick=(i==0?.31:.10)*Math.max(-2,Math.min(3,b+9))*smooth((3-b)/9);
    dx=reach*(.62*a[0]+.027*a[1]*(x-c)+sg*thick);
   }
   double near=smooth(-sg*h[i][0]/11);
   if(part.contains("ShortReverse")){
    double mid=i==0?-40:44;
    double support=smooth((y-80)/20)*smooth((127-y)/18);dx=h[i][0]*(.13+.54*support)+(x-mid)*(-.46+.32*support);
    dy+=near*(1.5-5*smooth((y-106)/16));dx-=near*.32*(x-mid)*smooth((y-99)/21);dx+=sg*near*1.3*smooth((y-89)/14)*smooth((126-y)/13);
   }else if(part.contains("ShortSide")||part.contains("ShortEar")||part.contains("Hair_Temple")){
    double blend=smooth((y-64)/35);
    double mid=i==0?-41:45;
    dx+=blend*(.16*h[i][0]+near*.21*(x-mid)*smooth((y-96)/15));
    dx-=near*.28*(x-mid)*smooth((y-107)/15);double trim=near*smooth((y-108)/14);dx-=trim*.49*(x-(i==0?-39:43));dy+=trim*(part.contains("Hair_Temple")?0:1.6+.13*sg*(x-mid));
    dy-=.75*near*smooth((y-94)/21);
    if(part.contains("ShortEar")){
     double joint=near*smooth((y-92)/13)*smooth((125-y)/15);
     dx-=sg*.85*joint;dy+=joint*.6;
    }
   }else if(part.contains("BangTemple")||part.contains("BangBridge")){
    dx+=.16*h[i][0]*smooth((y-39)/40);
   }else if(part.startsWith("Under_Edge_Hair_BangFine")){
    dx+=.14*(x-(i==0?-4:12))*smooth((y-33)/38);
   }else if(part.contains("LongFork")){
    double z=smooth((y-226)/10)*smooth((253-y)/10);
    dx+=sg*z*(i==0?.23:.004)*(sg*x-(i==0?37:43));
   }

   var edge=outlineFit[frame];
   var residual=detail[frame];
   double sideMix=smooth((x+40)/80),outer=smooth((Math.abs(x)-30)/28);
   double crown=(edge[0]+edge[1]+edge[2]+edge[3])*.25;
   double mid=(1-sideMix)*edge[4]+sideMix*edge[5];
   if(y<145&&part.contains("Hair_")&&!part.contains("Long")){
    double rise=smooth((y-11)/43);
    double frontWeight=part.contains("Bang")?1-.94*smooth((frame-441)/10.):1;
    dx+=frontWeight*.87*(crown*(1-rise)+mid*rise)*smooth((85-y)/42);
    dx+=outer*.64*edge[6+i]*smooth((y-45)/26)*smooth((128-y)/51);
   }
   if(part.contains("ShortEar")||part.contains("ShortSide")||part.contains("ShortReverse")||part.contains("Hair_Temple")){
    var r=residual[i];double taper=smooth((y-108)/16);
    double center=i==0?-41:45;
    dx+=smooth((y-76)/25)*(.57*r[0]*(1-taper)+.48*r[2]*taper+.037*r[1]*(x-center)*(1-taper));
    dx-=.17*taper*(x-center);
    dy+=taper*(.40*r[3]+.085*sg*(x-center));
   }
   if(part.contains("BangLong")||part.contains("BangFine")||part.contains("BangNeedle")){
    var r=residual[2];double end=smooth((y-82)/20);
    double followFringe=1-.89*smooth((frame-442)/9.);
    dx+=followFringe*smooth((y-44)/36)*(.62*r[0]*(1-end)+.54*r[2]*end+.034*r[1]*(x-7)*(1-end));
    dy+=followFringe*.42*end*r[3];
   }
   if(id.contains("Back")&&id.contains("Hair")){
    var r=residual[3+i];
    double band=smooth((y-193)/62)*smooth((384-y)/68);
    double backWeight=i==0?.18+.82*smooth((frame-419)/8.)*(1-smooth((frame-433)/11.)+smooth((frame-453)/8.)):1;
    dx+=backWeight*outer*(.51*edge[8+i]*smooth((y-92)/43)*smooth((172-y)/32)+band*(.6*r[0]+sg*.30*r[1]));
    double shoulder=Math.exp(-Math.pow((frame-415)/4.,2))+Math.exp(-Math.pow((frame-478)/4.,2));
    double relax=smooth(1-Math.abs(frame-(i==0?415:478))/6.);
    dx+=backWeight*outer*sg*1.55*shoulder*band*(1-1.53*relax);
    dx+=outer*relax*sg*.048*(Math.abs(x)-111)*band;
    dy+=backWeight*outer*shoulder*(3.3-2.8*relax)*smooth((y-143)/32)*smooth((232-y)/35);
   }
   if(!part.contains("Long")&&part.contains("Hair_")&&y<80){
    var a=edge20[frame];double top=(1-sideMix)*(.52*a[0]+.48*a[2])+sideMix*(.52*a[1]+.48*a[3]);
    dx+=.96*top*smooth((74-y)/43)*(part.contains("Bang")?.75:1);
   }
   if(i==0&&(part.contains("ShortEar")||part.contains("ShortSide")||part.contains("ShortReverse")||part.contains("Hair_Temple"))){
    double show=smooth(1-Math.abs(frame-407)/6.);
    double tip=smooth((y-103)/20);
    dx+=show*(smooth((y-74)/20)*smooth((118-y)/16)*(part.contains("ShortEar")?2.3:.6)-tip*.15*(x+38));
    dy+=show*tip*(.13*(x+42)-1.15);
   }
      if(part.contains("ShortEar")||part.contains("ShortSide")||part.contains("ShortReverse")){
    double exposed=i==0?smooth((frame-450)/9.)*smooth((490-frame)/10.):smooth((frame-408)/7.)*smooth((434-frame)/9.);
    dx-=sg*exposed*(i==0?.20:.40)*smooth((y-73)/19)*smooth((120-y)/17);
    dy+=exposed*.9*smooth((y-101)/18);
   }
      if(part.contains("ShortEar")||part.contains("ShortSide")||part.contains("ShortReverse")){
    double sideTurn=i==0?smooth((frame-450)/9.)*smooth((490-frame)/10.):smooth((frame-408)/7.)*smooth((434-frame)/9.);
    double taper=sideTurn*smooth((y-107)/15); if(i==1)dx-=1.42*smooth((frame-410)/5.)*smooth((421-frame)/3.)*smooth((y-106)/13);
    if(i==1)dx+=.6*sideTurn*smooth((y-107)/11); dx+=sg*taper*(part.contains("ShortEar")?1.22:1.60);
    dy+=taper*(part.contains("ShortEar")?.53:-.86);
   }
   double lean=smooth((frame-451)/10.)*smooth((490-frame)/8.);
   if(part.contains("Crown")&&i==1)dx-=.65*lean*smooth((x-14)/25)*smooth((68-y)/28);
      if(part.contains("BangFine")||part.contains("BangNeedle")||part.contains("BangLong")){
    double cover=(i==0?1.55*smooth((frame-441)/8.)*smooth((491-frame)/6.):1.25*smooth((frame-409)/6.)*smooth((429-frame)/7.));
    double brow=smooth((y-54)/20)*smooth((100-y)/15);
    dx+=cover*brow*(i==0?-.44:.74);
    dy+=cover*brow*2.06;
   }
   double fringe=smooth(1-Math.abs(frame-421)/8.);
   if(part.contains("BangLong")||part.contains("BangFine")||part.contains("BangNeedle")){
    dx+=fringe*smooth((y-38)/30)*(-.76+.034*(x-6)+1.24*smooth((y-84)/18));
    dy-=fringe*.48*smooth((y-65)/27);
   }
   if(i==1&&(part.contains("ShortEar")||part.contains("ShortSide")||part.contains("ShortReverse")||part.contains("Hair_Temple"))){
    double w=smooth((frame-407)/8.)*smooth((432-frame)/7.);
    double end=smooth((y-103)/15);
    dx+=w*end*(part.contains("Hair_Temple")?1.65:1.08);
    dy+=w*end*(part.contains("ShortEar")?3.3:2.45);
   }
   if(id.contains("Back")&&id.contains("Hair")){
    double b=smooth((y-191)/64)*smooth((380-y)/73);
    double pulse=smooth(1-Math.abs(frame-(i==0?478:415))/6.);
    double apex=smooth(1-Math.abs(frame-(i==0?478:415))/3.5);
    dx+=sg*outer*b*((i==0?2.65:.45)*apex-pulse*(i==0?1.12:.55));
    dy+=outer*((i==0?2:1.2)*apex-(i==0?2.75:1.15)*pulse)*smooth((y-140)/32)*smooth((234-y)/37);
   }
   return v.plus(new V(f*dx,f*dy));
  }
  V turn(V q,V old){
   double yaw=Math.max(-1,Math.min(1,delta("Jnose").x/39)),w=Math.abs(yaw),sg=side.equals("R")?-1:1;
   double near=Math.max(0,-sg*yaw),far=Math.max(0,sg*yaw),x=q.x-323,y=q.y-51;
   double dx=delta("Jchin").x;
   double[] e=bias[frame];int lr=sg<0?0:1;
   double fade=smooth((491-frame)/6.)*smooth((frame-398)/7.);
   double jaw=e[0]*fade*(.48+.43*smooth((frame-468)/10.));
   double clear=smooth((-yaw-.25)/.35);
   if(id.equals("Nose")){
    double[] f=faceRef[frame][2];
    double profile=smooth((f[2]-3)/8.5);
        // Keep the light above the ink compact. The bend is at the y=119 mesh row.
    double z=y-119;
    double lift=z<0?-4.65+1.97*Math.max(-3,z):-4.65+2.63*z;
    double bend=Math.signum(yaw)*profile*(1.95-1.53*Math.min(3,Math.abs(z)));
    // Slide the light toward the facial midline, tapering into the upper contour.
    double light=profile*cap((-z-2.99)/3);
    bend-=Math.signum(yaw)*light*(1.05+.34*Math.max(0,-z-6));
        lift+=z< -2.9?.52+.55*Math.min(6,-z-3):0;
    bend+=light*.82*(q.x-322.5);
    return q.plus(new V(.94*(f[0]-2.839)+.06*delta("Jnose").x+bend-.12*w*(x-2.84),profile*lift));
   }
   if(id.equals("LipUpper")||id.equals("LipLower")){
    double[] f=faceRef[frame][3];
    double u=x-3;
    double ratio=Math.max(.66,Math.min(1,.58*f[1]/14+.42*(1-.14*w)));
    double gap=.32*w*Math.tanh(u/2);
    return q.plus(new V(.93*(f[0]-3)+.07*delta("Jmouth").x+(ratio-1)*u-gap,.015*yaw*u-.78*Math.tanh((130.8-f[3])/2.8)-(.135+.055*w)*(y-130.8)));
   }
   if(throat()){
    double high=cap((185-y)/26);
    if(id.equals("ChinShadow"))return q.plus(new V(x*.23*w-2*w, -w*cap((164-y)/20)*(19-.46*x*yaw)));
        if(id.equals("Under_Neck"))return q.plus(new V((x*.2-1.5)*high*w,-w*high*4));
    double shade=smooth((179-y)/15);
    return q.plus(new V((x*.2-1.5)*high*w, -w*high*4+shade*(.34*x*yaw-2.75*w)-1.85*smooth((175-y)/10)));
   }
   if(id.contains("LongSide")){
    double root=cap((222-y)/112);
    double u=smooth((y-123)/78)*smooth((302-y)/42)*fade;
    double shrink=Math.min(.17,Math.max(0,-e[7+lr]/21));
    double center=sg<0?-44:47;
    return q.plus(new V(yaw*(3+6*root)-sg*near*root*2+u*(.84*e[5+lr]-shrink*(x-center+sg*9)),0));
   }
   if(id.equals("Chin")){
    double d=q.x-322.5;
    double bottom=xy[1];for(int n=3;n<xy.length;n+=2)bottom=Math.max(bottom,xy[n]);
    double above=981+(bottom-3900)/S-q.y;
    double edge=smooth(above/3.4)*smooth(w/.64);
    double out=Math.max(0,d*Math.signum(yaw));
    double tuck=Math.signum(yaw)*out*(.176+.433*smooth((8.8-above)/3.8)+(yaw<0?.101:.025)*smooth((above-8)/3.)-.155*smooth(1-Math.abs(frame-460)/3.)*smooth((above-5)/3.));
    return old.plus(new V(jaw-yaw*(Math.hypot(d,2)-2)*.49*cap((196-q.y)/3)-edge*tuck,-(1.15+1.45*smooth(1-Math.abs(frame-460)/3.))*edge*smooth((above-7)/4)*smooth(out/10.)));
   }
   if(id.equals("Face")||id.equals("JawLine")||id.equals("Under_Face")){
    double width=Math.hypot(x,3)-3;
    double h=smooth((y-50)/72);
    double pull=delta("Jhead").x*(1-h)+dx*h;
    V g=guide(2);double cheek=smooth((y-90)/28)*smooth((147-y)/16);
    return q.plus(new V(jaw*smooth((y-116)/30)+fade*cheek*.70*(e[1]+(e[2]-e[1])*smooth((x+16)/32))+.82*Piece.smooth((494-frame)/5.)*contour(x,y)+.85*g.x*cheek+pull-yaw*width*(.24+.13*h-.22*smooth((y-132)/12)),.90*g.y*cheek-yaw*x*.015*h+(id.equals("Face")?.57:-.40)*smooth((y-119)/17)*smooth((149-y)/8)));
   }
   if(id.equals("Under_Profile")){
    double v=(q.y-147)/15;v=v<.6?v*1.41:.846+(v-.6)*.385;double wide=1.08-.57*Math.pow(cap(v),6)-.36*Math.pow(1-cap(v),5);
    return new V(323+jaw*smooth((q.y-160)/37)+dx*(.76+.24*v)+x*wide-.31*yaw*Math.abs(x)*wide,88+107.8*v-6.25*v*v*Math.pow(x/34,2));
   }
   if(id.startsWith("Ear_")){
    return q.plus(new V((near*10+far*6)*-sg+(q.x-(side.equals("R")?270:374))*near*1.20,-2*near));
   }
   if(id.contains("Crown"))return q.plus(new V((4-3*smooth((y-25)/48))*yaw,0));
   if(id.contains("Back")){
    double root=smooth((y-53)/93);
    return q.plus(new V(yaw*(2-8*root)+x*.012*w+.78*fade*e[3+lr]*smooth((y-38)/69)*smooth((272-y)/81)*smooth((Math.abs(x)-30)/28),0));
   }
   if(id.contains("ShortSide")||id.contains("Temple")){
    double c=id.contains("ShortSide")?(sg<0?277:366):(sg<0?285:359);
    double gain=id.contains("ShortSide")?(sg<0?.04:.12):-.06;
    double u=smooth((y-44)/85);
    return q.plus(new V(yaw*(13+5*u)+(q.x-c)*gain*near+sg*far*2+(sg<0?-near*(1+2.6*u)-far*2.8:sg*near*1.4*(1-u)),near*(sg<0?10:11)*u));
   }

   if(id.contains("Bang")){
    double u=smooth((y-20)/77);
    double across=1-.56*smooth(Math.abs(x)/55);
    V flow=old.blend(q.plus(new V(yaw*(3+28*u*across)+x*.035*w,0)),.06+.80*w*w*w);
    V g=guide(0);double weight=smooth((y-11)/31)*(.92-.74*smooth(Math.abs(x)/38));
    weight*=1-clear*smooth((y-40)/23);
    if(id.startsWith("Under_Edge_Hair_Bang"))flow=flow.plus(new V(-.006*x*smooth((74-y)/19),-.12*smooth((74-y)/17)));
    if(id.contains("BangLong_C"))flow=flow.plus(new V(1.60*smooth((yaw-.49)/.36)*smooth((y-39)/24)*smooth((100-y)/20)*smooth((18-x)/15),0));
    if(id.contains("BangLong_C"))flow=flow.plus(new V(.42*Math.max(0,yaw)*smooth((y-25)/22)*smooth((91-y)/19),0));
    flow=flow.plus(new V(-3.7*clear*smooth((y-17)/27)*smooth((77-y)/25)*smooth((54-Math.abs(x))/27),0));
    V drift=guide(10).blend(guide(11),smooth((y-45)/30)*smooth((14-x)/20));
    double gain=smooth((494-frame)/6.)*smooth((y-12)/32)*(.53-.42*smooth(Math.abs(x)/39))*(1-.65*smooth((y-76)/19));
    gain*=1-smooth((w-.40)/.26)*smooth((y-39)/23);
    flow=flow.plus(new V(gain*drift.x,.58*gain*drift.y));
    double tip=smooth((y-70)/22);
    return flow.plus(new V(weight*g.x*(1-.45*tip),weight*Math.min(2.3,g.y)*(1-tip)-3.7*u*u-.025*yaw*x));
   }
   if(id.contains("Brow")||id.matches("(Under_Iris|Under_Sclera|Iris|LidFold|Sclera|Glint|LashUpper|LashLower)_[RL]")){
    boolean brow=id.contains("Brow");
    V d=delta("Jeye"+side),fit=adjust("eye."+side);
    double u=q.x-(side.equals("R")?301:345);
    double ex=d.x+fit.x*1.72+1.9*yaw;
    if(brow){
     var f=faceRef[frame][lr];
     double center=lr==0?-15:27.5,span=lr==0?16:21;
     double ratio=Math.max(.55,Math.min(1.26,.70*f[1]/span+.30*(1-.38*far+.12*near)));
     double u0=x-center;
     return q.plus(new V(.83*(f[0]-center)+.17*(ex-2*yaw)+u0*(ratio-1),.024*u0*yaw-(y-(lr==0?82.55:81.97))*((.04+.10*smooth(sg*u0/10))*w+(lr==0?.085+.072*far+.113*Math.exp(-Math.pow((frame-433)/1.36,2))*(1-.50*smooth(u0/6)):0))));
    }
    boolean left=side.equals("R");
    var ref=eyes[frame][left?0:1];
    double a=left?-18.907:25.094;
    double up=ref[1]/(left?29.667:28),lo=ref[2]/(left?20.333:19.667);
    double upper=Math.min(1.16,Math.max(.56,.89*up+.11*(1-.36*far+.06*near)))*(1-.065*far*far);
    double lower=Math.min(1.14,Math.max(.59,.77*lo+.23*upper));
    double ht=cap((11-ref[3])/3.6);
    double shift=.92*(ref[0]-a)+.08*(ex-.45*yaw);
    double k=upper+(lower-upper)*smooth((y-94)/9);
    double move=0;
    double bend=yaw*.019*u;
    if(id.contains("Iris")||id.startsWith("Glint")){
     k=.54*k+.46;
    }else if(id.startsWith("LashUpper")||id.startsWith("LidFold")){
     k=upper;
     move=.40*ht+bend+(y-93.5)*(.025*w-.045*smooth(Math.abs(u)/14));
     if(id.startsWith("LashUpper")){
      double center=1-smooth((Math.abs(x-a)-3)/5);
      // Redistribute the inner lash without moving the measured endpoints.
      double lob=left?(x< -17.5?0:x< -15?1.22:x< -12?1.10:-.88):(x>20.5?0:x>18?1.48:x>15?.44:0);
      shift-=sg*lob*k;
      double inner=smooth((-sg*(x-a)-2)/4);
      double edge=(1-center)*(.80+.18*inner);
      double endY=left?.26:.015;
      move+=edge*(endY+(y-93.5)*(.07*inner-.012)-move);
      move+=center*((left?.296:-.028)+(y-93.5)*(left?.015:.023)-move);
      // Ease the line weight separately while the gaze settles at rest.
      double finish=smooth((frame-489)/4.);
      if(finish>0)move+=finish*(.105*(y-93.5)+.025)/Math.max(.1,ease());
     }
    }else if(id.startsWith("LashLower")){
     k=lower;
     move=-.62*ht+.58*bend+.12*ht*(y-104)*smooth(Math.abs(u)/10);
    }else move=(.40-1.02*smooth((y-94)/9))*ht+.75*bend;
    return q.plus(new V(shift+(q.x-320-a)*(k-1),move));
   }
   return old;
  }
  void key(int t,Map<String,Float> p,CModel model){
   float a=alpha(p);if(t>398&&t<494&&id.equals("Under_Neck"))a=(float)Math.max(a,smooth(1-Math.abs(t-446)/12.));
   boolean still=!((t>15&&t<96)||(t>105&&t<189)||(t>198&&t<278)||(t>287&&t<389)||(t>398&&t<494)||(t>504&&t<566));
   if(kind.equals("rest")){
    times.add(t);opacity.add(still?1f:0f);coords.add(d.getDefaultKeyForm().getPositions().clone());return;
   }
   if(still&&id.startsWith("Hair_"))a=0;
   boolean neckKey=throat()&&(t>=397&&t<=495||t==0||t==566);
   if(neckKey){
    // Keep a key on either side of the turn for neck layers with no other motion.
   }else if(!face&&!arm){
    if(control.isEmpty())return;
    if((t<398||t>496)&&times.size()>1&&a==opacity.get(opacity.size()-1)&&a==opacity.get(opacity.size()-2)){
     times.set(times.size()-1,t);return;
    }
   }else{
    boolean moving=face?(t>=198&&t<=278||t>=287&&t<=389||t>=398&&t<=566||t>=15&&t<=96||t>=105&&t<=189):t>=15&&t<=389;
    if(!moving&&t!=0&&t!=566&&t!=390&&t!=397&&t!=14)return;
    if(!face&&t>390&&t!=566)return;

   }
   times.add(t);opacity.add(a);
   float[] pos=d.getDefaultKeyForm().getPositions().clone();
   if((throat()&&t>398&&t<494)||(face||arm)&&((t>15&&t<96)||(t>105&&t<189)||(t>198&&t<278)||(t>287&&t<389)||(t>398&&t<494)||(t>504&&t<566))){
    var def=model.getDeformer(new CDeformerId(target));
    for(int i=0;i<xy.length;i+=2){
     V v=warp(new V(320+(xy[i]-1024)/S,981+(xy[i+1]-3900)/S),p);
     if(id.equals("Face")||id.equals("Under_Face")||id.startsWith("Under_Edge_Forearm")){
      var pt=def.transformLocalToCanvas(new GVector2(pos[i],pos[i+1]),new GVector2(),0);
      double mix=id.contains("Forearm")?.10:.07*cap(Math.abs(delta("Jnose").x)/38)+.09*cap(delta("Jcrown").y/68);
      v=v.blend(new V(320+(pt.getX()-1024)/S,981+(pt.getY()-3900)/S),mix);
     }
     if(t>398&&t<494){
      V q=new V(320+(xy[i]-1024)/S,981+(xy[i+1]-3900)/S);
      if(feature()||throat()||id.matches("(Under_Iris|Under_Sclera|Iris|LidFold|Sclera|Glint|LashUpper|LashLower)_[RL]"))v=q;
      v=v.blend(turn(q,v),ease());
      if(t>=489&&!feature()&&!id.matches("(Under_Iris|Under_Sclera|Iris|LidFold|Sclera|Glint|LashUpper|LashLower)_[RL]")&&!id.equals("Chin")&&!throat()&&!id.contains("LongSide")){
       double end=(t-489)/5.;
       if(id.equals("Under_Profile"))v=v.blend(turn(q,v),.82);
       if(!id.equals("Under_Profile")){
        double relax=id.contains("Bang")?.98*smooth(end):((id.contains("Hair")||id.contains("Ear")||id.contains("Temple"))?smooth(Math.min(1,(1.22-.29*smooth((.66-end)/.35))*end)):.80*smooth(end));
        v=v.blend(q,relax);
       }
       if(id.contains("Back")&&id.contains("Hair"))v=v.plus(new V(-1.31*Math.tanh((q.x-323)/30),-.53).mul(Math.sin(Math.PI*end)*(1-.61*end)*smooth((q.y-65)/40)*smooth((251-q.y)/66)));
       if(id.contains("Crown"))v=v.plus(new V(-.26*Math.tanh((q.x-323)/30),0).mul(Math.sin(Math.PI*end)*smooth((q.y-56)/38)));
       if(id.equals("Face"))v=v.plus(new V(0,1.20*smooth((q.y-175)/11)*Math.sin(Math.PI*end)));
       if(id.contains("Bang"))v=v.plus(new V(.29*Math.sin(Math.PI*end)*smooth((end-.1)/.45)*smooth((q.y-94)/23)*smooth((157-q.y)/17)*smooth((350-q.x)/21)+1.0*Math.sin(Math.PI*end)*(1-end)*smooth((q.y-82)/32),0));
      }
     }
     if(t>398&&t<494&&(id.contains("Hair_")||id.contains("BangBridge")||id.contains("TempleSkin")))v=refine(new V(320+(xy[i]-1024)/S,981+(xy[i+1]-3900)/S),v);
     if(id.equals("Ear_R")&&!extra&&t>398&&t<414)v=v.plus(new V(-5.8*smooth(1-Math.abs(t-407)/6.),0));
     if(t>398&&t<494){
      double xx=v.x-320,yy=v.y-51;
      if(id.contains("TempleSkin")){
       double toward=side.equals("R")?1:-1;
       double amount=smooth((toward*delta("Jnose").x-7)/24)*ease();
       v=v.plus(new V(-toward*amount*4.1,amount*(yy-95)*.15));
      }
      double turnX=Math.max(-1,Math.min(1,delta("Jnose").x/39))*ease();
      if(id.contains("Back")&&!id.contains("Hand")||id.contains("Crown")||id.contains("BangOuter")){
       double sign=Math.signum(xx), lead=Math.max(0,turnX*sign),trail=Math.max(0,-turnX*sign);
       double edge=smooth((Math.abs(xx)-39)/24);
       double sweep=smooth((yy-52)/31)*smooth((125-yy)/22);
       double bulge=lead*((sign<0?4.8:2.95)*sweep-1.65*Math.exp(-Math.pow((yy-54)/11,2))-1.8*Math.exp(-Math.pow((yy-128)/17,2)));
       double follow=trail*(1.3*sweep-.8*Math.exp(-Math.pow((yy-49)/14,2)));
       v=v.plus(new V(sign*edge*(bulge+follow)*smooth((yy-17)/19)*smooth((172-yy)/30),0));
      }
      if(id.contains("Hair_")||id.startsWith("Under_Back")||id.startsWith("Under_SideBack")){
       double left=Math.max(0,-turnX),right=Math.max(0,turnX);
       double sideEdge=smooth((Math.abs(xx)-45)/17);
       double adjust=0;
       if(xx<0){
        if(id.contains("Short")||id.contains("Bang")||id.contains("Temple"))
         adjust+=left*(5.35*Math.exp(-Math.pow((yy-53)/8.8,2))+1.6*Math.exp(-Math.pow((yy-62)/8.,2)));
        else adjust-=left*1.84*Math.exp(-Math.pow((yy-47)/10.,2));
        adjust+=right*1.08*Math.exp(-Math.pow((yy-59)/12.,2));
       }else{
        adjust+=right*2.38*Math.exp(-Math.pow((yy-50)/15.,2));
        if(id.contains("Bang")||id.contains("Short")||id.contains("Temple"))adjust-=right*2.45*Math.exp(-Math.pow((yy-80)/13.,2));
        adjust-=left*.8*Math.exp(-Math.pow((yy-62)/8.,2));
       }
       v=v.plus(new V(sideEdge*adjust*smooth((yy-20)/12)*smooth((110-yy)/16),0));
      }
      if(id.equals("Chin")){
       double taper=smooth((147-yy)/4)*smooth((yy-134)/5)*Math.abs(turnX);
       v=v.plus(new V(-.18*turnX*taper,-.34*taper));
      }
      if(id.startsWith("Ear_")&&!extra){
       double facing=id.equals("Ear_R")?smooth((t-450)/9.)*smooth((490-t)/10.):smooth((t-408)/7.)*smooth((434-t)/9.);
       double s=id.equals("Ear_R")?-1:1;
       double xx0=xx-s*(1.1+1.2*smooth((yy-94)/18))*facing;
       double open=s<0?smooth((t-462)/6.)*smooth((480-t)/6.):1;
       double inner=smooth(((s<0?48:51)-s*xx0)/16);
       double amount=s<0?1.1+11.2*open:9.5;
       double lobe=smooth((yy-95)/13);
       double extension=amount*(.235+.765*inner)+(s>0?1.28:.44)*lobe;
       v=v.plus(new V(xx0-xx-s*extension*facing,(1.04+(s<0?6.2+4.0*open:9.15)*smooth((yy-92)/20))*facing));
      }
      if(id.startsWith("Ear_")&&extra){
       double shift=id.equals("Ear_R")?smooth((t-450)/9.)*smooth((490-t)/10.):-smooth((t-408)/7.)*smooth((434-t)/9.);
       v=v.plus(new V(2.30*shift,1.43*Math.abs(shift)));
      }
      if(id.equals("Face")||id.equals("Under_Profile")||id.equals("JawLine")){
       double jawWeight=Math.exp(-Math.pow((t-462)/(t<462?2.12:2.40),2))+.47*Math.exp(-Math.pow((t-478)/1.85,2));
       jawWeight-=.097*Math.exp(-Math.pow((t-461)/.63,2))+.116*Math.exp(-Math.pow((t-463)/.65,2)); double swing=smooth((t-462)/1.65)*smooth((468-t)/3.)*smooth((yy-126)/10)*smooth((150-yy)/5)*smooth((25-xx)/20); double flank=smooth((t-462)/3.)*smooth((478-t)/5.)*smooth((yy-118)/10)*smooth((141-yy)/11)*smooth((-xx-3)/14);
       double jawR=smooth((t-407)/7.)*smooth((430-t)/6.)*smooth((yy-135)/6)*smooth((150-yy)/6)*smooth((xx+18)/14);
       double jawL=smooth((t-416)/6.)*smooth((430-t)/6.)*smooth((yy-131)/10)*smooth((150-yy)/6)*smooth((-xx-24)/9);
       v=v.plus(new V(1.75*swing+3.7*flank+.94*jawR+1.25*jawL,.49*jawR-.2*jawL-.51*swing));
       double bend=jawWeight*smooth((yy-125)/13)*smooth((152-yy)/6)*smooth((24-xx)/23)*smooth((xx+34)/18);
       double cheek=(1+.45*smooth((t-410)/5.)*smooth((421-t)/3.))*smooth((t-407)/8.)*smooth((432-t)/7.)*smooth((yy-107)/12)*smooth((135-yy)/12)*smooth((xx-3)/25);
       if(id.equals("Under_Profile")){
        double apron=jawWeight*smooth((yy-120)/18)*smooth((23-xx)/20);
        v=v.plus(new V(-5.2*apron-2.35*cheek,4.65*apron+1.1*jawWeight*smooth((yy-128)/13)*smooth((23-xx)/14)));
       }else v=v.plus(new V(-1.93*bend-2.35*cheek,4.33*bend+.42*jawWeight*smooth((yy-130)/9)*smooth((151-yy)/7)*smooth((24-xx)/12)*smooth((xx+16)/14)));
      }
      if(id.equals("Under_Profile")||id.equals("Face")||id.equals("JawLine")||id.equals("Chin")){
       double travel=1.42*Math.exp(-Math.pow((t-461)/.76,2))+1.30*Math.exp(-Math.pow((t-463)/.61,2))+4.35*Math.exp(-Math.pow((t-465)/1.12,2));
       double band=smooth((v.y-51-122)/12)*smooth((148-(v.y-51))/5)*smooth((27-(v.x-320))/14);
       double f=t-398;
       double right=2.55*Math.exp(-Math.pow((f-16)/4.,2))+1.25*Math.exp(-Math.pow((f-24)/6.,2))+2.70*Math.exp(-Math.pow((f-34)/3.,2))-1.28*Math.exp(-Math.pow((f-45)/4.,2))-.94*Math.exp(-Math.pow((f-56)/5.,2))+1.67*Math.exp(-Math.pow((f-64)/1.6,2))+1.25*Math.exp(-Math.pow((f-73)/6.,2))+1.94*Math.exp(-Math.pow((f-79)/2.4,2))-.75*Math.exp(-Math.pow((f-85)/3.,2));
       double center=3-18*Math.sin(Math.PI*f/48.);
       double rim=smooth((v.x-320-center+3)/13)*smooth((v.y-51-130)/9)*smooth((146-(v.y-51))/5);
       v=v.plus(new V(travel*band+right*rim,0));
      }
      if(id.equals("Under_Back_R")){
       double fill=smooth((t-451)/8.)*smooth((489-t)/9.)*smooth((yy-62)/24)*smooth((147-yy)/34)*smooth((-xx-30)/18);
       v=v.plus(new V(-5.5*fill,0));
      }
      if(id.equals("Under_Back_L")){
       double[] rim=edge21[t];
       double e=.45*rim[1]+.55*rim[3];
       v=v.plus(new V(.88*e*smooth((xx-6)/23)*smooth((66-yy)/29)*ease(),0));
      }
     }
     if(kind.equals("turncap")){
      double xx=(xy[i]-1024)/S,yy=930+(xy[i+1]-3900)/S;
      if(t>398&&t<494)v=new V(320+xx*(1+.068*smooth((yy-70)/36)),51+yy+Math.max(0,yy-65)*.91);else v=new V(320+(xy[i]-1024)/S,981+(xy[i+1]-3900)/S);
     }
     if(kind.equals("turnbase")){
      double peak=smooth((t-462)/7.)*smooth((480-t)/7.);
      double inset=t>398&&t<494?6.35*(1-peak)+.30*peak:7.3*(1-peak)+.55*peak;
      v=new V(320+(xy[i]-1024)/S-14*(1-smooth((delta("Jnose").x-11)/25))-inset,981+(xy[i+1]-3900)/S);
     }
     if(kind.equals("turnbase")&&t>398&&t<494&&Math.min(t-398,494-t)<=5){
      double u=smooth((5-Math.min(t-398,494-t))/3.);
      v=v.blend(new V(355+.42*((xy[i]-1024)/S-45),133+.29*(981+(xy[i+1]-3900)/S-132)),u);
     }
     if(kind.equals("turnbase")&&t>=439&&t<=451){
      double blend=smooth(1-Math.abs(t-445)/6.);
      v=v.blend(new V(354+.31*((xy[i]-1024)/S-45),133+.26*(981+(xy[i+1]-3900)/S-132)),blend);
     }
     if(t>398&&t<494&&face)v=cheekLock(separate(v,i,t),i,t);
     var u=def.transformCanvasToLocal(new GVector2((float)(1024+(v.x-320)*S),(float)(3900+(v.y-981)*S)),new GVector2(),0);
     pos[i]=u.getX();pos[i+1]=u.getY();
    }
   }
   coords.add(pos);
  }
  void bindHair(CModelSource m,CParameterGuid guid,PrintWriter out)throws Exception{
   String name=d.getId().toString();
   if(!name.startsWith("Hair_"))return;
   var rot=new CRotationDeformerSource(m);
   String key="Pivot"+name;
   rot.setId(new CDeformerId(key));rot.setLocalName(key);
   rot.setTargetDeformerGuid(d.getTargetDeformerGuid());
   rot.setCircleRadiusOnCanvas(13);rot.setHandleLengthOnCanvas(28);
   int top=0,base=0;
   for(int i=0;i<xy.length;i+=2){if(xy[i+1]<xy[top+1])top=i;if(xy[i+1]>xy[base+1])base=i;}
   var forms=new ArrayList<CFormGuid>();float[] keys=new float[times.size()];
   double restAngle=0,peak=0,travel=0;
   float startX=0,startY=0;
   for(int i=0;i<keys.length;i++){
    keys[i]=times.get(i);
    var p=coords.get(i);
    float x=p[top],y=p[top+1];
    double dir=Math.atan2(p[base+1]-y,p[base]-x);
    if(i==0){restAngle=dir;startX=x;startY=y;}
    float a=(float)(.65*Math.IEEEremainder(dir-restAngle,Math.PI*2));
    peak=Math.max(peak,Math.abs(Math.toDegrees(a)));
    travel=Math.max(travel,Math.hypot(x-startX,y-startY));
    double c=Math.cos(a),s=Math.sin(a);
    for(int j=0;j<p.length;j+=2){
     double u=p[j]-x,v=p[j+1]-y;
     p[j]=(float)(u*c+v*s);p[j+1]=(float)(v*c-u*s);
    }
    var f=new CRotationDeformerForm();f.setScale(1);f.setOriginX(x);f.setOriginY(y);f.setAngle((float)Math.toDegrees(a));
    rot.getKeyforms().add(f);f.setGuid(new CFormGuid(UUID.randomUUID()));f.setup(m,rot);forms.add(f.getGuid());
   }
   var grid=rot.getKeyformGridSource();
   grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),forms);
   m.getRootPart().addChild(rot,-1);d.setTargetDeformerGuid(rot.getGuid());
   out.println(name+","+key+","+target+","+keys.length+","+peak+","+travel);
  }

  void finish(CModelSource m,CParameterGuid guid)throws Exception{
   if(times.isEmpty())return;
   // Spread the last turn correction over four intervals without changing endpoints.
   if(face&&!id.matches("(Under_Iris|Under_Sclera|Iris|LidFold|Sclera|Glint|LashUpper|LashLower)_[RL]")&&!id.equals("Chin")&&!throat()&&!id.contains("LongSide")){
    int first=times.indexOf(490),last=times.indexOf(494);
    if(first>=0 && last==first+4){
     float[] a=coords.get(first),b=coords.get(last);
     for(int i=first+1;i<last;i++){
      float f=(i-first)*.25f;
      float[] p=coords.get(i);
      float weight=id.contains("Bang")?.07f:0f;
      for(int j=0;j<p.length;j++)p[j]+=weight*((1-f)*a[j]+f*b[j]-p[j]);
     }
    }
   }
   var ids=new ArrayList<CFormGuid>();float[] keys=new float[times.size()];
   d.getKeyforms().clear();
   for(int i=0;i<keys.length;i++){
    keys[i]=times.get(i);
    var f=new CArtMeshForm(d,(d.getId().toString().startsWith("Under_ShortReverse")&&keys[i]>398&&keys[i]<494)?540:(id.equals("Under_Profile")&&keys[i]>398&&keys[i]<494)?((Math.abs(keys[i]-462)<=3||Math.abs(keys[i]-478)<=2)?538:537):(id.startsWith("Under_Edge_Hair_Bang")&&keys[i]>398&&keys[i]<494)?(id.contains("Sweep")||id.contains("Needle")?544:555):(id.startsWith("Under_Edge_Hair_Crown")&&keys[i]>398&&keys[i]<494)?539:order,opacity.get(i),coords.get(i),CoordType.Companion.b());
    if(keys[i]>398&&keys[i]<494){
     String name=d.getId().toString();
     double fade=smooth(Math.min(keys[i]-398,494-keys[i])/6.);
     int lr=name.endsWith("_R")?0:1;
     var h=hairFit[(int)keys[i]];
     double k=0;
     if(name.startsWith("Hair_LongFork"))k=lr==0?-.012:.046;
     if(name.startsWith("Hair_LongSide"))k=lr==0?-.065:.055;
     if(name.matches("Under_(WispSleeve|SideSleeve)_.*|Hair_BackWispLow_.*"))k=lr==0?.008:.047;
     if(name.matches("Hair_(ShortSide|Temple)_.*"))k=lr==0?-.018:.035;
     if(name.matches("Hair_Long(Fork|Side)_L")){
      double phase=keys[i]-398;
      double[] at={0,15,20,26,29,35,38,42,47,53,59,62,65,69,77,81,84,87,94,96};
      double[] tone={0,.03,.055,-.076,-.088,.060,.045,-.072,.054,.066,.015,-.026,.068,-.036,-.055,-.055,.027,-.022,.036,0};
      for(int j=1;j<at.length;j++)if(phase<=at[j]){k+=tone[j-1]+(tone[j]-tone[j-1])*smooth((phase-at[j-1])/(at[j]-at[j-1]));break;}
     }
     if(name.matches("Under_(WispSleeve|SideSleeve)_.*|Hair_BackWispLow_.*")){
      double pulse=smooth(1-Math.abs(keys[i]-(lr==0?415:478))/6.);
      k+=pulse*(lr==0?-.022:.018);
     }
     if(name.matches("Under_(WispSleeve|SideSleeve)_.*|Hair_BackWispLow_.*")){
      double peak=smooth(1-Math.abs(keys[i]-(lr==0?478:415))/6.);
      k+=.032+.047*peak+.039*smooth(1-Math.abs(keys[i]-421)/5.);
     }
     if(name.matches("Ear_[LR]"))k=-.016*smooth(1-Math.abs(keys[i]-(lr==0?470:421))/18.);
     if(name.matches("Hair_(ShortSide|ShortEar|Temple)_L"))k+=.021*smooth(1-Math.abs(keys[i]-421)/16.);
     if(name.matches("Hair_(BackWisp|Crown|BangTemple)_[LR]")){
      double band=smooth(1-Math.abs(keys[i]-(lr==0?462:415))/12.);
      k+=(name.contains("BackWisp")?.091:.033)*(.4+.9*band);
     }
     if(name.matches("Hair_LongSide_R|Hair_LongRoot_R"))k+=.042;
     if(name.matches("Hair_BackCore_[LR]"))k+=.038;
     if(name.equals("LipUpper"))k=.095;
     if(name.equals("Nose"))k=.049;
     if(name.matches("Ear_[LR]|Under_EarBowl_."))k=.095;
     if(name.matches("Hair_(ShortSide|ShortEar|Temple)_[RL]|Under_ShortReverse_[RL]")){
      double at=keys[i]-398,turn=lr==1?smooth((at-11)/8)*smooth((36-at)/8):smooth((at-61)/8)*smooth((83-at)/7);
      if(lr==1)turn*=1.55*smooth(1-Math.abs(at-23)/4.)-.55;
      k+=(name.contains("ShortEar")?.025:name.contains("Reverse")?.083:(lr==0?.067:.046))*turn;
     }
     if(k<0){float v=(float)(1+fade*k);f.setMultiplyColor(new CFloatColor(v,v,v,1));}
     if(k>0){float v=(float)(fade*k*.32);f.setScreenColor(new CFloatColor(v,v,v,0));}
     if(name.matches("Face|Under_Profile|Under_TurnTemple_L|Under_TempleSkin_.|Chin|Neck|Under_Neck|ChinShadow")){
      double power=name.equals("ChinShadow")?.205:name.contains("Neck")?.078:.105;
      float a=(float)(fade*power);
      f.setScreenColor(new CFloatColor(a,a,a*.91f,0));
     }
    }

    f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());
   }
   var grid=d.getKeyformGridSource();
   grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
  }
 }
}
