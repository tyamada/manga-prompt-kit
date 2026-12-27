package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Changes {
 public static void main(String[] args)throws Exception{
  var dir=Path.of(args[0]);
  var a=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r30/viewer/Nagi.moc3"))).instantiateModel();
  var b=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  var ds=a.getDrawableViews();
  if(ds.length!=416||b.getDrawableViews().length!=ds.length)throw new AssertionError();
  var delta=new double[ds.length];var counts=new int[ds.length];
  var first=new int[ds.length];var last=first.clone();
  try(var out=new PrintWriter(dir.resolve("changes.csv").toFile())){
   out.println("mesh,changedFrames,firstTotal,lastTotal,maxVertexDeltaPx");
   for(int t=0;t<567;t++){
    a.findParameterView("ParamBoneFrame").setValue(t);b.findParameterView("ParamBoneFrame").setValue(t);a.update();b.update();
    var cap=b.findDrawableView("Under_TurnCap");
    if(cap.getDrawOrder()!=300||((t<=398||t>=494)&&cap.getOpacity()!=0))throw new AssertionError("cap "+t);
    var base=b.findDrawableView("Under_TurnTemple_L");
    if((t==470&&base.getOpacity()<.65)||base.getDrawOrder()!=533||((t<=398||t>=494)&&base.getOpacity()!=0))throw new AssertionError("base "+t);
    for(int i=0;i<ds.length;i++){
     var d=ds[i];var e=b.findDrawableView(d.getId());var expectedOrder=d.getId().equals("Under_Profile")&&(Math.abs(t-462)<=3||Math.abs(t-478)<=2)?538:d.getDrawOrder();
     float[] p=d.getVertexPositions(),q=e.getVertexPositions();
     boolean patch=(d.getId().startsWith("Under_TempleBang_")||d.getId().equals("Under_Neck")||d.getId().equals("Under_TurnTemple_L")&&Math.min(t-398,494-t)<=5||d.getId().equals("Under_TurnCap")||d.getId().equals("Ear_R")&&t<414)&&t>398&&t<494;
     if(p.length!=q.length||(expectedOrder!=e.getDrawOrder()&&!(d.getId().matches("Under_Edge_Hair_Bang(Sweep|Needle).*")&&t>398&&t<494))||(!patch&&d.getOpacity()!=e.getOpacity())||!Arrays.equals(d.getIndices(),e.getIndices()))throw new AssertionError(d.getId()+" "+t);
     if(d.getId().startsWith("Brow_")){
      var ink=b.findDrawableView(d.getId().replace("Brow_","BrowInk_"));
      if(!Arrays.equals(p,q)||!Arrays.equals(p,ink.getVertexPositions())||d.getDrawOrder()!=ink.getDrawOrder()||ink.getOpacity()!=(t>398&&t<494?1:0)||ink.getOpacity()+e.getOpacity()!=1)throw new AssertionError("ink "+t);
     }
     if(!patch&&d.getOpacity()!=e.getOpacity()||expectedOrder!=e.getDrawOrder())throw new AssertionError(d.getId());
     if(Arrays.equals(p,q))continue;
     if(t<=398||t>=494)throw new AssertionError(d.getId()+" "+t);
     if(counts[i]++==0)first[i]=t;last[i]=t;
     for(int j=0;j<p.length;j+=2)delta[i]=Math.max(delta[i],Math.hypot(q[j]-p[j],q[j+1]-p[j+1])*2048*930/3718);
    }
   }
   for(int i=0;i<ds.length;i++)out.println(ds[i].getId()+","+counts[i]+","+first[i]+","+last[i]+","+delta[i]);
  }
  System.out.println("PASS 416 x 567");
 }
}
