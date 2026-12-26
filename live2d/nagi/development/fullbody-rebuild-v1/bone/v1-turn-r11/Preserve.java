package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Preserve{
 public static void main(String[] args)throws Exception{
  Path dir=Path.of(args[0]);
  var a=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r10/viewer/Nagi.moc3"))).instantiateModel();
  var b=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  var ad=a.getDrawableViews();
  try(var out=new PrintWriter(dir.resolve("preserve.csv").toFile())){
   out.println("total,changedMeshes,maxDeltaPx,maxOpacityChange,changedOrders,chinTipDeltaPx,lowestDeltaPx,eyeChanges,neckChanges,longChanges,chinChanges");
   for(int t=0;t<567;t++){
    a.findParameterView("ParamBoneFrame").setValue(t);b.findParameterView("ParamBoneFrame").setValue(t);a.update();b.update();
    int n=0,o=0,eye=0,neck=0,hair=0,jaw=0;double pos=0,alpha=0,chin=0,low=0;
    for(var d:ad){
     var e=b.findDrawableView(d.getId());
     float[] p=d.getVertexPositions(),q=e.getVertexPositions();
     if(!Arrays.equals(p,q))n++;
     if(!Arrays.equals(p,q)||d.getDrawOrder()!=e.getDrawOrder()||d.getOpacity()!=e.getOpacity()){
      String id=d.getId();
      if(id.matches("(Under_Iris|Under_Sclera|Iris|LidFold|Sclera|Glint|LashUpper|LashLower)_[RL]"))eye++;else if(!id.matches("Under_Brow_R|Brow_[RL]|Nose|LipUpper|LipLower"))throw new AssertionError(id);
      if(id.matches("ChinShadow|Neck|Under_Neck"))neck++;
      if(id.contains("LongSide"))hair++;
      if(id.equals("Chin"))jaw++;
     }
     if(d.getDrawOrder()!=e.getDrawOrder())o++;
     alpha=Math.max(alpha,Math.abs(d.getOpacity()-e.getOpacity()));
     double floor=1e4,other=1e4;
     for(int i=0;i<p.length;i+=2){
      double err=Math.hypot(q[i]-p[i],q[i+1]-p[i+1])*2048*930/3718;
      pos=Math.max(pos,err);
      if(d.getId().equals("Chin")){
       if(p[i+1]<floor){floor=p[i+1];chin=err;}
       other=Math.min(other,q[i+1]);
      }
     }
     if(d.getId().equals("Chin"))low=Math.abs(floor-other)*2048*930/3718;
    }
    out.println(t+","+n+","+pos+","+alpha+","+o+","+chin+","+low+","+eye+","+neck+","+hair+","+jaw);
   }
  }System.out.println("PASS 567");
 }
}
