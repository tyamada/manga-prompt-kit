package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Changes {
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);
  var a=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r46/viewer/Nagi.moc3"))).instantiateModel();
  var b=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  var ds=a.getDrawableViews();
  if(ds.length!=607||b.getDrawableViews().length!=ds.length)throw new AssertionError();
  var delta=new double[ds.length];var counts=new int[ds.length];
  var first=new int[ds.length];var last=first.clone();
  try(var out=new PrintWriter(dir.resolve("changes.csv").toFile())){
   out.println("mesh,changedFrames,firstTotal,lastTotal,maxVertexDeltaPx");
   for(int t=0;t<567;t++){
    a.findParameterView("ParamBoneFrame").setValue(t);b.findParameterView("ParamBoneFrame").setValue(t);a.update();b.update();
    for(var d:b.getDrawableViews())if(d.getId().startsWith("Tip_Hair_")&&d.getOpacity()!=b.findDrawableView(d.getId().substring(4)).getOpacity())throw new AssertionError("idle "+t);
    for(var view:b.getDrawableViews())if(view.getId().startsWith("Contour45_") && view.getOpacity()!=(t==398+Integer.parseInt(view.getId().substring(10))?1:0))throw new Error("outside "+t);
    for(int i=0;i<ds.length;i++){
     var d=ds[i];var e=b.findDrawableView(d.getId());
     if(d.getId().startsWith("Contour45_")){if(d.getOpacity()!=e.getOpacity())throw new AssertionError();continue;}
     float[] p=d.getVertexPositions(),q=e.getVertexPositions();
     if(!Arrays.equals(d.getIndices(),e.getIndices())||(!d.getId().startsWith("Contour45_")&&d.getDrawOrder()!=e.getDrawOrder()))throw new AssertionError(d.getId());
     if(d.getOpacity()!=e.getOpacity()||!Arrays.equals(p,q)){
      if(d.getOpacity()!=e.getOpacity())throw new AssertionError(d.getId()+" "+t);
      if(counts[i]++==0)first[i]=t;last[i]=t;
      for(int j=0;j<p.length;j++){if(p[j]!=q[j])throw new Error(d.getId()+" "+t);delta[i]=Math.max(delta[i],2048*Math.abs(p[j]-q[j]));}
     }
    }
   }
   for(int i=0;i<ds.length;i++)if(!ds[i].getId().startsWith("Contour45_"))out.println(ds[i].getId()+","+counts[i]+","+first[i]+","+last[i]+","+delta[i]);
  }
  System.out.println("PASS 607 x 567");
 }
}
