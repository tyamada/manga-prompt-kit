package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Changes {
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);
  var a=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r36/viewer/Nagi.moc3"))).instantiateModel();
  var b=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  var hair=new HashSet<String>();for(String row:Files.readAllLines(dir.resolve("../v1-turn-r33/pivots.csv")))if(row.startsWith("Hair_Short")){hair.add(row.split(",")[0]);hair.add("Tip_"+row.split(",")[0]);}var ds=a.getDrawableViews();
  if(ds.length!=475||b.getDrawableViews().length!=ds.length)throw new AssertionError();
  var delta=new double[ds.length];var counts=new int[ds.length];
  var first=new int[ds.length];var last=first.clone();
  try(var out=new PrintWriter(dir.resolve("changes.csv").toFile())){
   out.println("mesh,changedFrames,firstTotal,lastTotal,maxVertexDeltaPx");
   for(int t=0;t<567;t++){
    a.findParameterView("ParamBoneFrame").setValue(t);b.findParameterView("ParamBoneFrame").setValue(t);a.update();b.update();
    for(var d:b.getDrawableViews())if(d.getId().startsWith("Tip_Hair_")&&d.getOpacity()!=b.findDrawableView(d.getId().substring(4)).getOpacity())throw new AssertionError("idle "+t);
    for(int i=0;i<ds.length;i++){
     var d=ds[i];var e=b.findDrawableView(d.getId());
     float[] p=d.getVertexPositions(),q=e.getVertexPositions();
     if(hair.contains(d.getId())){if(e.getOpacity()!=d.getOpacity())throw new AssertionError();continue;}if(!Arrays.equals(d.getIndices(),e.getIndices())||d.getDrawOrder()!=e.getDrawOrder()||d.getOpacity()!=e.getOpacity())throw new AssertionError(d.getId());
     if(!Arrays.equals(p,q))throw new AssertionError(d.getId()+" "+t);
    }
   }
   for(int i=0;i<ds.length;i++)if(!hair.contains(ds[i].getId()))out.println(ds[i].getId()+","+counts[i]+","+first[i]+","+last[i]+","+delta[i]);
  }
  System.out.println("PASS 463 x 567");
 }
}
