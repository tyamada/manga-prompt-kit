package fresh;
import java.io.*;import java.nio.file.*;import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Probe43 {
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);
 try(var out=new PrintWriter("probe.csv")){
 out.println("rev,frame,opacity10,opacity11,peakLongPx,peakMesh,peakOpacityChange,mesh");
 for(int r:new int[]{42,43}){
 var m=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r"+r+"/viewer/Nagi.moc3"))).instantiateModel();
 var prev=new HashMap<String,float[]>();var op=new HashMap<String,Float>();
 for(int i=0;i<=96;i++){
 m.findParameterView("ParamBoneFrame").setValue(398+i);m.update();
 double peak=0,delta=0;String name="",id="";
 for(var d:m.getDrawableViews()){
 String key=d.getId();if(!key.contains("Hair")&&!key.startsWith("Edge43"))continue;
 float a=d.getOpacity();Float b=op.put(key,a);if(b!=null&&Math.abs(a-b)>delta){delta=Math.abs(a-b);id=key;}
 if(!key.matches("(Tip_)?Hair_Long.*"))continue;
 float[] p=d.getVertexPositions(),q=prev.put(key,p.clone());if(q==null||a==0)continue;
 for(int j=0;j<p.length;j+=2){double u=2048*Math.hypot(p[j]-q[j],p[j+1]-q[j+1]);if(u>peak){peak=u;name=key;}}
 }
 out.printf(Locale.ROOT,"%d,%d,%.3f,%.3f,%.4f,%s,%.3f,%s%n",r,i,op.get("Hair_Refine50_10"),op.get("Hair_Refine50_11"),peak,name,delta,id);
 }}}}}
