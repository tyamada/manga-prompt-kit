package fresh;
import com.live2d.sdk.cubism.core.*;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import static java.lang.Math.*;
class Probe{
 static CubismModel load(Path dir)throws Exception{return CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();}
 public static void main(String[]args)throws Exception{
 Path dir=Path.of(args[0]);var m=load(dir);var old=load(dir.resolve("../v1-turn-r51"));
 var ids=new LinkedHashMap<String,String>();var groups=new LinkedHashSet<String>();
 for(var s:Files.readAllLines(dir.resolve("rig.csv")).subList(1,213)){var a=s.split(",");ids.put(a[0],a[2]);groups.add(a[2]);}
 var seams=Files.readAllLines(dir.resolve("../v1-turn-r44/seams.csv"));seams.remove(0);
 try(var o=new PrintWriter(dir.resolve("probe.csv").toFile())){
 o.println("frame,control,value,peakPx,seamPx,visibleFlips,otherPx");
 for(int i=0;i<=96;i++){
 int t=i+398;m.findParameterView("ParamBoneFrame").setValue(t);old.findParameterView("ParamBoneFrame").setValue(t);old.update();
 for(int sign:new int[]{0,-1,1}){
 for(String g:groups)m.findParameterView(g).setValue(sign);
 m.update();double other=0;var peak=new HashMap<String,Double>();var gap=new HashMap<String,Double>();int flips=0;
 for(var v:m.getDrawableViews()){
 String id=v.getId();if(id.startsWith("Detail51_")||v.getOpacity()<.001)continue;var a=v.getVertexPositions();var b=old.findDrawableView(id).getVertexPositions();
 double d=0;for(int j=0;j<a.length;j+=2)d=max(d,1536*hypot(a[j]-b[j],a[j+1]-b[j+1]));
 if(ids.containsKey(id))peak.merge(ids.get(id),d,Math::max);else other=max(other,d);
 var ix=v.getIndices();for(int j=0;j<ix.length;j+=3)if(Between.area(a,ix,j)*Between.area(b,ix,j)<=0)flips++;
 }
 for(var s:seams){var z=s.split(",");String id=z[0];var a=m.findDrawableView(id);if(a.getOpacity()<.001)continue;
 var u=a.getVertexPositions();var v=m.findDrawableView("Tip_"+id).getVertexPositions();int j=2*Integer.parseInt(z[1]),k=2*Integer.parseInt(z[2]);gap.merge(ids.get(id),1536*hypot(u[j]-v[k],u[j+1]-v[k+1]),Math::max);}
 for(var g:groups)o.println(i+","+g+","+sign+","+peak.getOrDefault(g,0.)+","+gap.getOrDefault(g,0.)+","+flips+","+other);
 }}}
 }
}
