package fresh;
import java.nio.file.*;
import java.io.*;
import java.util.*;
class Trace62{
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]);var m=Probe.load(dir);Motion.load(dir);
 var targets=new HashMap<String,double[]>();
 for(String row:Files.readAllLines(dir.resolve("audit/warp.csv"))){
 var a=row.split(",");if(!a[0].equals("k"))targets.put(a[0]+a[1]+"_"+a[2],new double[]{Double.parseDouble(a[3]),Double.parseDouble(a[4])});}
 try(var out=new PrintWriter(dir.resolve("audit/projection.csv").toFile())){
 out.println("k,lock,maxControlError,rootError,joinError");
 for(int k=0;k<193;k++){
 float t=398+k*.5f;Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();
 for(String id:List.of("Short_R","Short_L","Long_R","Long_L")){
 var d=m.findDrawableView("Inner60_R62_"+id);var v=d.getVertexPositions();
 if(d.getOpacity()<.999||v.length!=330)throw new Error();
 double peak=0,first=0,last=0;
 for(int row=0;row<=16;row++){
 var a=targets.get(k+id+"_"+row);double dist=99999;
 for(int i=0;i<v.length;i+=2)dist=Math.min(dist,Math.hypot(390+1536*v[i]-a[0],1446-1536*v[i+1]-a[1]));
 if(row==0)first=dist;if(row==16)last=dist;peak=Math.max(peak,dist);}
 out.println(k+","+id+","+peak+","+first+","+last);
 }}}}}
