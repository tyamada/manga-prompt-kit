package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
class TestInput{
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);var d=Path.of(args[0]);var root=d.resolve("../v1-fit-r80");
  Motion.load(root);var model=Probe.load(root);
  var frames=Files.readAllLines(root.resolve("../v1-fit-r78/reference-ids.csv"));
  var meshes=model.getDrawableViews();
  try(var out=new PrintWriter(d.resolve("input-test.csv").toFile())){
   out.println("total,motion,frame,parameter,base,test,drawables,peakPx,worst,examples");
   for(int i=0;i<567;i++){
    var r=frames.get(i+1).split(",");if(r[2].equals("idle"))continue;
    model.findParameterView("ParamBoneFrame").setValue(i);
    Motion.apply(i,(id,v)->model.findParameterView(id).setValue(v));model.update();
    var base=new float[meshes.length][];
    for(int k=0;k<meshes.length;k++)if(meshes[k].getOpacity()>=.01)base[k]=meshes[k].getVertexPositions().clone();
    for(String id:new String[]{"ParamTwistR","ParamTwistL","ParamSoleR","ParamSoleL","ParamMouthForm","ParamEyeBallX","ParamEyeBallY","ParamMouthOpenY"}){
     var param=model.findParameterView(id);float v=param.getValue(),target=v+.25f*(param.getMaximumValue()-v);
     param.setValue(target);model.update();double peak=0;String worst="";var changed=new ArrayList<String>();
     for(int k=0;k<meshes.length;k++)if(base[k]!=null){
      var b=base[k];var a=meshes[k].getVertexPositions();double max=0;
      for(int j=0;j<a.length;j+=2)max=Math.max(max,Math.hypot(a[j]-b[j],a[j+1]-b[j+1])*2048*930/3718);
      if(max>.01)changed.add(meshes[k].getId());
      if(max>peak){peak=max;worst=meshes[k].getId();}
     }
     out.printf("%d,%s,%s,%s,%.4f,%.4f,%d,%.4f,%s,%s%n",i,r[2],r[3],id,v,target,changed.size(),peak,worst,String.join("|",changed.subList(0,Math.min(6,changed.size()))));
     param.setValue(v);model.update();
    }
   }
  }
 }
}
