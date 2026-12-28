package fresh;
import java.nio.file.*;
import java.io.*;
import java.util.*;
class Guard{
 public static void main(String[]args)throws Exception{
 var dir=Path.of(args[0]);var a=Probe.load(dir.resolve("../v1-turn-r52"));var b=Probe.load(dir);Motion.load(dir);
 try(var o=new PrintWriter(dir.resolve("guard.csv").toFile())){
 o.println("boneFrame,unplannedChanges,drawOrderInversions,visibleDetails");
 var old=a.getDrawableViews();if(old.length!=970||b.getDrawableViews().length!=1102)throw new Error();
 for(int k=0;k<=1132;k++){
 float t=k*.5f;if(k%2==1&&(t<398||t>494))continue;
 for(var m:List.of(a,b)){Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();}
 int different=0,visible=0,inversions=0;
 for(var d:old){
 var v=b.findDrawableView(d.getId());
 if((!Arrays.equals(d.getVertexPositions(),v.getVertexPositions())&&!(t>398&&t<494&&d.getId().matches("Tip_Hair_(ShortSide|ShortEar|Temple)_[RL]")))||d.getOpacity()!=v.getOpacity()||!Arrays.equals(d.getIndices(),v.getIndices()))different++;
 }
 var active=new ArrayList<com.live2d.sdk.cubism.core.CubismDrawableView>();
 for(var v:b.getDrawableViews())if(v.getOpacity()>.001){if(v.getId().startsWith("Detail51_"))visible++;if(!v.getId().startsWith("Detail51_R53_"))active.add(v);}
 active.sort(Comparator.comparingInt(d->d.getDrawOrder()));int last=Integer.MIN_VALUE;
 for(var v:active){int order=a.findDrawableView(v.getId()).getDrawOrder();if(order<last)inversions++;last=order;}
 o.println(t+","+different+","+inversions+","+visible);if((t<=398||t>=494)&&visible!=0)throw new Error();}
 }}
}
