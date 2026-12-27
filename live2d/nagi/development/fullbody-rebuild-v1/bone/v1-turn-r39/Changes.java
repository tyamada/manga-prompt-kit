package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Changes {
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);
  var a=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r38/viewer/Nagi.moc3"))).instantiateModel();
  var b=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  var ds=a.getDrawableViews();
  if(ds.length!=481||b.getDrawableViews().length!=ds.length+10)throw new AssertionError();
  var delta=new double[ds.length];var counts=new int[ds.length];
  var first=new int[ds.length];var last=first.clone();
  try(var out=new PrintWriter(dir.resolve("changes.csv").toFile())){
   out.println("mesh,changedFrames,firstTotal,lastTotal,maxVertexDeltaPx");
   for(int t=0;t<567;t++){
    a.findParameterView("ParamBoneFrame").setValue(t);b.findParameterView("ParamBoneFrame").setValue(t);a.update();b.update();
    for(var d:b.getDrawableViews())if(d.getId().startsWith("Tip_Hair_")&&d.getOpacity()!=b.findDrawableView(d.getId().substring(4)).getOpacity())throw new AssertionError("idle "+t);
    for(var view:b.getDrawableViews())if(view.getId().startsWith("Lock39_") && (t<=409||t>=480||t>=429&&t<=462)&&view.getOpacity()!=0)throw new Error("outside "+t);
    for(int i=0;i<ds.length;i++){
     var d=ds[i];var e=b.findDrawableView(d.getId());
     float[] p=d.getVertexPositions(),q=e.getVertexPositions();
     if(!Arrays.equals(d.getIndices(),e.getIndices())||d.getDrawOrder()!=e.getDrawOrder()||d.getOpacity()!=e.getOpacity())throw new AssertionError(d.getId());
     if(!Arrays.equals(p,q))throw new AssertionError(d.getId()+" "+t);
    }
   }
   for(int i=0;i<ds.length;i++)out.println(ds[i].getId()+","+counts[i]+","+first[i]+","+last[i]+","+delta[i]);
  }
  System.out.println("PASS 481 x 567");
 }
}
