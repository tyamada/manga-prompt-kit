package fresh;
import com.live2d.cubism.doc.model.*;
import com.live2d.graphics3d.rendering.RenderType;
import java.io.*;
import java.util.*;
public class Switches {
 public static void main(String[] args){
  try{
   var m=CModelSource.Companion.a(new File(args[0],"NagiBoneMeshV1.cmo3"),false);
   try(var log=new PrintWriter(new File(args[0],"switches.csv"),"UTF-8")){
    log.println("variant,fill,closedLid,openMouth,palm,dorsal,baseHand,baseLip,baseEye");
    for(int k=-1;k<=1;k++){
     for(var p:m.getAllParameters()){
      String key=p.getId().toString();
      if(key.startsWith("ParamFill")||key.equals("ParamMouthOpenY"))p.setDefaultValue(Math.abs(k));
      if(key.equals("ParamEyeLOpen")||key.equals("ParamEyeROpen"))p.setDefaultValue(1-Math.abs(k));
      if(key.startsWith("ParamHandView"))p.setDefaultValue(k);
     }
     var model=m.createModelInstance(RenderType.NORMAL);
     int[] n=new int[8];
     for(var a:model.getAllArtMeshes()){
      String id=a.getId().toString();
      if(a.getCalculatedForm().getOpacity()!=1)continue;
      int j=id.startsWith("Under")?0:id.startsWith("Swap_Closed")?1:id.startsWith("Swap_Palm")?3:id.startsWith("Swap_Dorsal")?4:id.startsWith("Swap_")?2:id.startsWith("Finger")||id.startsWith("HandBack")?5:id.startsWith("Lip")?6:id.matches("(Glint|Sclera|LashUpper|LashLower|LidFold|Iris)_[LR]")?7:-1;
      if(j>=0)n[j]++;
     }
     var expected=k==0?new int[]{0,0,0,0,0,32,2,12}:new int[]{131,2,4,k==1?32:0,k==-1?32:0,0,0,0};
     if(!Arrays.equals(n,expected))throw new IllegalStateException(Arrays.toString(n));
     log.println(k+","+Arrays.toString(n).replaceAll("[^0-9,]",""));
     model.dispose();
    }
   }
   System.out.println("PASS switches");System.exit(0);
  }catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
}
