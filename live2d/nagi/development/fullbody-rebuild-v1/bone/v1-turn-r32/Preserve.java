package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Preserve{
 public static void main(String[] args)throws Exception{
  Path dir=Path.of(args[0]);
  var a=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("../v1-turn-r31/viewer/Nagi.moc3"))).instantiateModel();
  var b=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
  var ad=a.getDrawableViews();
  try(var out=new PrintWriter(dir.resolve("preserve.csv").toFile())){
   out.println("total,changedMeshes,maxDeltaPx,maxOpacityChange,changedOrders,chinTipDeltaPx,lowestDeltaPx,eyeChanges,neckChanges,longChanges,chinChanges");
   for(int t=0;t<567;t++){
    a.findParameterView("ParamBoneFrame").setValue(t);b.findParameterView("ParamBoneFrame").setValue(t);a.update();b.update();
    int n=0,o=0,eye=0,neck=0,hair=0,jaw=0;double pos=0,alpha=0,chin=0,low=0;
    for(var d:ad){if(t>398&&t<494&&d.getId().matches("Nose|LipUpper|LipLower|(Under_)?(Iris|Sclera)_.|Glint_.|Lash.*|LidFold_.|Face|Under_Profile|JawLine|Under_Back_[RL]|Under_SideBack_[RL]|Under_TempleBang_[RL]|Under_TurnCap|Ear_[RL]|Under_EarBowl_[RL]|Under_TurnTemple_L|Brow_.*|Under_Edge_Hair_Bang(Sweep|Needle).*|(Under_Edge_)?Hair_(Crown.*|Bang.*|Short.*|Temple.*|Long.*|Bang(Long|Fine|Temple).*|Back.*|SideBack.*)|Under_(TempleSkin|ShortReverse|LongBehindEar|BangBridge|SideSleeve|WispSleeve)_.*"))continue;
     var e=b.findDrawableView(d.getId());
     float[] p=d.getVertexPositions(),q=e.getVertexPositions();
     boolean wing=d.getId().matches("Chin|Neck|Under_Neck|ChinShadow")&&t>398&&t<494; if(!wing&&!Arrays.equals(p,q))n++;
     if(!Arrays.equals(p,q)||d.getDrawOrder()!=e.getDrawOrder()||d.getOpacity()!=e.getOpacity()){
      String id=d.getId();
      if(!wing)throw new AssertionError(id+" "+t);
      if(id.matches("ChinShadow|Neck|Under_Neck"))neck++;
      if(id.contains("LongSide"))hair++;

     }
     if(d.getDrawOrder()!=e.getDrawOrder())o++;
     if(!d.getId().equals("Under_Neck"))alpha=Math.max(alpha,Math.abs(d.getOpacity()-e.getOpacity()));
     double floor=1e4,other=1e4;
     for(int i=0;i<p.length;i+=2){
      double err=Math.hypot(q[i]-p[i],q[i+1]-p[i+1])*2048*930/3718;
      if(!wing)pos=Math.max(pos,err);
      if(d.getId().equals("Chin")){
       if(p[i+1]<floor){floor=p[i+1];chin=err;}
       other=Math.min(other,q[i+1]);
      }
     }
     if(d.getId().equals("Chin")){low=Math.abs(floor-other)*2048*930/3718;for(int k=0;k<p.length;k+=2)if(p[k+1]-floor<1e-6&&(p[k]!=q[k]||p[k+1]!=q[k+1]))jaw++;if(low>0||jaw>0)throw new AssertionError("tip "+t); }
    }
    out.println(t+","+n+","+pos+","+alpha+","+o+","+chin+","+low+","+eye+","+neck+","+hair+","+jaw);
   }
  }System.out.println("PASS 567");
 }
}
