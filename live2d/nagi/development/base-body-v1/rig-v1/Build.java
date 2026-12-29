import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.param.*;
import com.live2d.cubism.doc.model.deformer.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.type.*;
import java.io.*;import java.util.*;
import java.nio.file.*;
import com.live2d.graphics3d.rendering.RenderType;
class Build{
 static CModelSource m;
 static Map<String,CParameterSource> pars=new LinkedHashMap<>();
 static Map<String,CRotationDeformerSource> rot=new LinkedHashMap<>();
 static Map<String,Float> base=new HashMap<>(),scale=new HashMap<>();
 static Map<String,Float> lengths=new HashMap<>();
 static Map<String,String> parent=new HashMap<>();
 static void add(ACDeformerSource d,String id,String target,ACForm form,String...keys){
 d.setId(new CDeformerId(id));d.setLocalName(id);
 if(target!=null)d.setTargetDeformerGuid(rot.get(target).getGuid());
 form.setGuid(new CFormGuid(UUID.randomUUID()));((ACDeformerForm)form).setOpacity(1);
 if(d instanceof CRotationDeformerSource r)r.getKeyforms().add((CRotationDeformerForm)form);
 else ((CWarpDeformerSource)d).getKeyforms().add((CWarpDeformerForm)form);
 m.getRootPart().addChild(d,m.getRootPart().getChildren().size());
 var grid=d.getKeyformGridSource();grid.setInitialKeyform(form.getGuid());form.setup(m,d);grid.setup(d);
 for(String k:keys){
 var p=pars.get(k);if(p==null)continue;
 grid.addKey(p.getMinValue(),p.getGuid());grid.addKey(p.getMaxValue(),p.getGuid());
 if(p.getMinValue()<-.001&&p.getMaxValue()>.001)grid.addKey(0,p.getGuid());
 }
 }
 static Map<String,Float> values(com.live2d.cubism.doc.model.interpolator.KeyformOnGrid item){
 Map<String,Float> out=new HashMap<>();
 for(var key:item.a().a())for(var en:pars.entrySet())if(key.getParameterGuid().equals(en.getValue().getGuid()))out.put(en.getKey(),base.get(en.getKey())+scale.get(en.getKey())*key.getValue());
 return out;
 }
 static void bone(String[] line){
 String n=line[1],par=line[2],fx=line[6];boolean root=n.equals("Base");
 float angle=Float.parseFloat(line[3]),length=Float.parseFloat(line[4]),width=Float.parseFloat(line[5]);
 lengths.put(n,length);parent.put(n,par);
 var r=new CRotationDeformerSource(m);rot.put(n,r);
 var first=new CRotationDeformerForm();first.setScale(1);
 r.setCircleRadiusOnCanvas(8);r.setHandleLengthOnCanvas(Math.max(10,length));
 boolean absolute=par.equals("-");
 String xkey=absolute?(root?"X":"X"+n):"L"+par,ykey=absolute?(root?"Y":"Y"+n):"V"+par;
 add(r,"Rot"+n,absolute?null:par,first,"A"+n,xkey,ykey);
 for(var item:r.getKeyformGridSource().getKeyformsOnGrid()){
 var q=values(item);var f=r.getKeyForm(item.b());
 f.setOriginX(absolute?q.get(xkey):q.getOrDefault("L"+par,lengths.get(par)));
 f.setOriginY(absolute?q.get(ykey):q.getOrDefault("V"+par,0f));
 f.setAngle(q.getOrDefault("A"+n,angle));f.setScale(1);
 }
 if(!root)warp(n,n,width,fx);
 }
 static void warp(String name,String n,float width,String fx){
 var d=new CWarpDeformerSource(m);d.setRow(2);d.setCol(2);d.setQuadTransform(true);
 var form=new CWarpDeformerForm();form.setPositions(new float[18]);
 boolean face=!name.equals(n),pivot=pars.containsKey("V"+n);
 String side=name.substring(name.length()-1);
 boolean lid=name.startsWith("Lid");
 add(d,"Warp"+name,n,form,"L"+n,"V"+n,fx,face&&!lid?name+"Side":"-",lid?"EyeSide"+side:face?name+"Up":"-",lid?"EyeUp"+side:"-");
 for(var item:d.getKeyformGridSource().getKeyformsOnGrid()){
 var q=values(item);float[] pts=new float[18];var f=d.getKeyForm(item.b());
 float span=q.getOrDefault("L"+n,lengths.get(n)),v=q.getOrDefault("V"+n,0f),gain=q.getOrDefault(fx,0f);
 for(int i=0;i<9;i++){
 int u=i%3,b=i/3;float x=span*u/2,y=width*(b-1);
 if(pivot){x=span+width*(u-1);y+=v;}
 if(fx.equals("Cup"))y+=gain*(b-1)*(u==0?0:u==1?2.1f:3.1f);
 if(fx.equals("Pad"))y*=1+gain*u*.135f;
 if(face){
 // The local X axis points up the neck. Keep facial surfaces upright.
 float height=fx.equals("Blink")?17-15.5f*gain:fx.equals("Mouth")?1.6f+10*gain:7;
 x=span+q.getOrDefault(name+"Up",0f)+(u-1)*height;
 y=q.getOrDefault(name+"Side",0f)+(b-1)*width;
 if(lid){x=span+q.get("EyeUp"+side)+(u-1)*height;y=q.get("EyeSide"+side)+(b-1)*width;}
 }
 pts[i*2]=x;pts[i*2+1]=y;
 }
 f.setPositions(pts);
 }
 }
 static void foot(String id,float x,float y){
 var r=new CRotationDeformerSource(m);rot.put(id,r);lengths.put(id,0f);
 var f=new CRotationDeformerForm();f.setScale(1);f.setOriginX(x);f.setOriginY(y);
 add(r,"Rot"+id,null,f);
 }
 static void build()throws Exception{
 m=new CModelSource("Nagi Base Rig v1",true);m.getCanvas().setPixelSize(1184,1586);
 var lines=Files.readAllLines(Path.of("rig.txt"));
 for(String line:lines)if(line.startsWith("P ")){
 var s=line.split(" ");var p=new CParameterSource();p.setId(new CParameterId("Param"+s[1]));p.setName(s[1]);p.setGuid(new CParameterGuid(UUID.randomUUID()));
 base.put(s[1],Float.parseFloat(s[5]));scale.put(s[1],Float.parseFloat(s[6]));p.setMinValue(Float.parseFloat(s[2]));p.setMaxValue(Float.parseFloat(s[3]));p.setDefaultValue(Float.parseFloat(s[4]));p.setDecimalPlaces(5);
 m.getParameterSourceSet().add(p,pars.size());m.getRootParameterGroup().add(p,pars.size());pars.put(s[1],p);
 }
 m.setup();
 for(String line:lines)if(line.startsWith("F ")){var s=line.split(" ");foot(s[1],Float.parseFloat(s[2]),Float.parseFloat(s[3]));}
 for(String line:lines)if(line.startsWith("B "))bone(line.split(" "));
 warp("LidR","Head",24,"Blink");warp("LidL","Head",24,"Blink");warp("Nose","Head",7,"-");warp("Lips","Head",20,"Mouth");
 m.setup();
 if(!m.saveModel(new File("NagiBaseRig.cmo3"),false))throw new IOException();
 }
 static void check()throws Exception{
 var src=CModelSource.Companion.a(new File("NagiBaseRig.cmo3"),false);
 var model=src.createModelInstance(RenderType.NORMAL);
 System.out.println("loaded "+model.getAllDeformers().size()+" "+src.getParameterSourceSet().getSources().size());
 try(var writer=new PrintWriter("eval.csv");var faces=new PrintWriter("face.csv")){
 for(String line:Files.readAllLines(Path.of("input.txt"))){
 String[] s=line.split(" ");int j=2;
 for(var p:pars.values())model.getParameterSet().setValue(p.getId(),Float.parseFloat(s[j++]));
 src.updateModelInstances();
 writer.print(s[0]+","+s[1]);
 for(String n:rot.keySet()){
 if(n.startsWith("Foot"))continue;
 var r=(CRotationDeformer)model.getDeformer(new CDeformerId("Rot"+n));var a=r.getCalculatedForm();
 writer.print(","+a.getOriginX()+","+a.getOriginY());
 if(n.equals("Base"))continue;
 var d=(CWarpDeformer)model.getDeformer(new CDeformerId("Warp"+n));var pts=d.getCalculatedForm().getPositions();
 int ix=pars.containsKey("V"+n)?8:10;
 writer.print(","+pts[ix]+","+pts[ix+1]);
 }
 for(String part:new String[]{"LidR","LidL","Nose","Lips"}){
 var w=(CWarpDeformer)model.getDeformer(new CDeformerId("Warp"+part));var u=w.getCalculatedForm().getPositions();
 faces.print(u[8]+","+u[9]+","+Math.hypot(u[10]-u[8],u[11]-u[9])+(part.equals("Lips")?"":","));
 }
 faces.println();writer.println();
 }
 }
 System.out.println("done");
 }
 public static void main(String[] args){
 try{build();check();}catch(Throwable t){t.printStackTrace();System.exit(1);}System.exit(0);
 }
}
