package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
class Guard{
 public static void main(String[]args)throws Exception{
  var root=Path.of(args[0]);Motion.load(root);
  var a=Probe.load(root.resolve("../v1-fit-r80"));var b=Probe.load(root);
  var changed=new HashSet<String>();
  for(String s:Files.readAllLines(root.resolve("changes.csv")))changed.add(s.split(",")[1]);
  try(var out=new PrintWriter(root.resolve("guard.csv").toFile())){
   out.println("frame,changedMeshes,unexpected,peakPx");
   var av=a.getDrawableViews();var bv=b.getDrawableViews();
   if(av.length!=bv.length)throw new IOException();
   for(int i=0;i<=1132;i++){
    float t=i*.5f;
    for(var m:List.of(a,b)){
     Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();
    }
    int count=0,bad=0;double peak=0;
    for(int j=0;j<av.length;j++){
     var x=av[j];var y=bv[j];var name=x.getId().toString();
     if(!name.equals(y.getId().toString())||x.getOpacity()!=y.getOpacity()||x.getDrawOrder()!=y.getDrawOrder())bad++;
     if(!Arrays.equals(x.getVertexPositions(),y.getVertexPositions())){
      count++;
      var u=x.getVertexPositions();var v=y.getVertexPositions();double delta=0;
      for(int k=0;k<u.length;k+=2)delta=Math.max(delta,Math.hypot(u[k]-v[k],u[k+1]-v[k+1])*2048*930/3718);
      peak=Math.max(peak,delta);
      if(!changed.contains(name)||((t<=135||t>=146)&&delta>.001))bad++;
     }
    }
    out.println(t+","+count+","+bad+","+peak);
   }
  }
 }
}
