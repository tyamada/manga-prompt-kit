package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Changes {
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);
  var a=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r34/viewer/Nagi.moc3"))).instantiateModel();
  var b=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  var ds=a.getDrawableViews();
  if(ds.length!=424||b.getDrawableViews().length!=ds.length+11)throw new AssertionError();
  var delta=new double[ds.length];var counts=new int[ds.length];
  var first=new int[ds.length];var last=first.clone();
  try(var out=new PrintWriter(dir.resolve("changes.csv").toFile())){
   out.println("mesh,changedFrames,firstTotal,lastTotal,maxVertexDeltaPx");
   for(int t=0;t<567;t++){
    a.findParameterView("ParamBoneFrame").setValue(t);b.findParameterView("ParamBoneFrame").setValue(t);a.update();b.update();
    for(var d:b.getDrawableViews())if(d.getId().startsWith("Hair_Refine")&&((t<=398||t>=494)&&d.getOpacity()!=0))throw new AssertionError("idle "+t);
    for(int i=0;i<ds.length;i++){
     var d=ds[i];var e=b.findDrawableView(d.getId());
     float[] p=d.getVertexPositions(),q=e.getVertexPositions();
     if(!Arrays.equals(d.getIndices(),e.getIndices())||d.getDrawOrder()!=e.getDrawOrder()||d.getOpacity()!=e.getOpacity())throw new AssertionError(d.getId());
     if(Arrays.equals(p,q))continue;
     if(t<=398||t>=494)throw new AssertionError(d.getId()+" "+t);
     if(counts[i]++==0)first[i]=t;last[i]=t;
     for(int j=0;j<p.length;j+=2)delta[i]=Math.max(delta[i],Math.hypot(q[j]-p[j],q[j+1]-p[j+1])*2048*930/3718);
    }
   }
   for(int i=0;i<ds.length;i++)out.println(ds[i].getId()+","+counts[i]+","+first[i]+","+last[i]+","+delta[i]);
  }
  System.out.println("PASS 424 x 567");
 }
}
