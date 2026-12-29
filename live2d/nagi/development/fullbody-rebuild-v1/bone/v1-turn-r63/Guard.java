package fresh;
import java.nio.file.*;
import java.io.*;
import java.util.*;
class Guard{
 public static void main(String[]args)throws Exception{
 var dir=Path.of(args[0]);var a=Probe.load(dir.resolve("../v1-turn-r62"));var b=Probe.load(dir);Motion.load(dir);
 var newKeys=Motion.keys;Motion.keys=new float[97][44];Motion.load(dir.resolve("../v1-turn-r62"));var oldKeys=Motion.keys;try(var o=new PrintWriter(dir.resolve("guard.csv").toFile())){
 o.println("boneFrame,unexpectedBeyondTolerance,maxOtherVertexPx,peakMesh,maxOpacityDelta,drawOrderInversions,visibleDetails");
 var old=a.getDrawableViews();if(old.length!=1453||b.getDrawableViews().length!=1453)throw new Error();
 for(int k=0;k<=1132;k++){
 float t=k*.5f;if(k%2==1&&(t<398||t>494))continue;
 for(var m:List.of(a,b)){Motion.keys=(m==a?oldKeys:newKeys);Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();}
 double maxPos=0,maxAlpha=0;String worst="";int different=0,visible=0,inversions=0;
 for(var d:old){
 var v=b.findDrawableView(d.getId());
 double diff=0;var p=d.getVertexPositions();var q=v.getVertexPositions();for(int i=0;i<p.length;i++)diff=Math.max(diff,Math.abs(p[i]-q[i])*2048);double op=Math.abs(d.getOpacity()-v.getOpacity());maxAlpha=Math.max(maxAlpha,op);boolean outside=!(t>398&&t<494&&d.getId().matches("(Tip_)?Hair_(BackCore|BackInner|SideBack|BackWisp|LongRoot|LongSide|LongFork)_[RL]|Inner60_Back|Inner60_R62_Long_[RL]"));if(outside&&diff>maxPos){maxPos=diff;worst=d.getId();}if((outside&&diff>.002)||(op>1e-5&&!(t>398&&t<494&&d.getId().matches("Under_Edge_Hair_(Short|Temple|Long).*|Under_(Side)?Back_[RL]|Detail51_R54_Short_L_32")))||!Arrays.equals(d.getIndices(),v.getIndices()))different++;
 }
 var active=new ArrayList<com.live2d.sdk.cubism.core.CubismDrawableView>();
 for(var v:b.getDrawableViews())if(v.getOpacity()>.001){if(v.getId().startsWith("Skin55_"))visible++;active.add(v);}
 active.sort(Comparator.comparingInt(d->d.getDrawOrder()));int last=Integer.MIN_VALUE;
 for(var v:active){if(t>398&&t<494&&v.getId().matches("(Tip_)?Hair_LongRoot_[RL]"))continue;int order=a.findDrawableView(v.getId()).getDrawOrder();if(order<last)inversions++;last=order;}
 o.println(t+","+different+","+maxPos+","+worst+","+maxAlpha+","+inversions+","+visible);}
 }}
}
