package fresh;
import java.util.*;
import java.nio.file.*;
import java.io.*;
class Isolation {
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var m=Probe.load(dir);var map=new LinkedHashMap<String,String>();
 for(String s:Files.readAllLines(dir.resolve("rig.csv")).subList(1,213)){var a=s.split(",");map.put(a[0],a[2]);}
 try(var out=new PrintWriter(dir.resolve("independent.csv").toFile())){
 out.println("frame,control,value,movingTargetMeshes,otherChanged,peakPx");
 for(int f:new int[]{3,23,48,72,94}){
 m.findParameterView("ParamBoneFrame").setValue(398+f);m.update();var base=new HashMap<String,float[]>();
 for(var d:m.getDrawableViews())base.put(d.getId(),d.getVertexPositions().clone());
 for(var g:new LinkedHashSet<>(map.values())){
 var key=m.findParameterView(g);
 for(int sign:new int[]{-1,1}){
 key.setValue(sign);m.update();int count=0,bad=0;double peak=0;
 for(var d:m.getDrawableViews()){
 var a=base.get(d.getId());var b=d.getVertexPositions();if(Arrays.equals(a,b))continue;
 if(!g.equals(map.get(d.getId())))bad++;
 else if(d.getOpacity()>.01){count++;for(int j=0;j<a.length;j+=2)peak=Math.max(peak,1536*Math.hypot(b[j]-a[j],b[j+1]-a[j+1]));}
 }
 out.println(f+","+g+","+sign+","+count+","+bad+","+peak);}
 key.setValue(0);
 }}}}
}
