package fresh;
import java.nio.file.*;
import java.io.*;
import java.util.*;
class Order64{
 public static void main(String[]args)throws Exception{
 var dir=Path.of(args[0]);var a=Probe.load(dir.resolve("../v1-turn-r63"));var b=Probe.load(dir);Motion.load(dir);
 try(var f=new PrintWriter(dir.resolve("audit/order.csv").toFile())){
 f.println("k,mesh,opacity,movePx,behindNeck,behindEar,aboveShoulder,belowShoulder,neckBoundsPx");
 for(int k=0;k<193;k++){
 float t=398+.5f*k;
 for(var m:List.of(a,b)){Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();}
 for(var d:b.getDrawableViews()){
 String id=d.getId();if(!id.matches("(Tip_)?Hair_(BackCore|BackInner|SideBack|BackWisp|LongRoot|LongSide|LongFork)_[RL]|Inner60_Back|Inner60_R62_Long_[RL]"))continue;
 String side=id.endsWith("_L")?"L":"R";int order=d.getDrawOrder();
 var p=a.findDrawableView(id).getVertexPositions();var q=d.getVertexPositions();double delta=0;
 for(int i=0;i<p.length;i+=2)delta=Math.max(delta,1536*Math.hypot(p[i]-q[i],p[i+1]-q[i+1]));
 int shoulder=b.findDrawableView("Shoulder_"+side).getDrawOrder();
 double[] l={1e6,1e6},r={-1e6,-1e6},top={1e6,1e6},bt={-1e6,-1e6};
for(int n=0;n<2;n++){var v=n==0?q:b.findDrawableView("Neck").getVertexPositions();for(int j=0;j<v.length;j+=2){l[n]=Math.min(l[n],v[j]);r[n]=Math.max(r[n],v[j]);top[n]=Math.min(top[n],v[j+1]);bt[n]=Math.max(bt[n],v[j+1]);}}
double w=Math.max(0,Math.min(r[0],r[1])-Math.max(l[0],l[1])),h=Math.max(0,Math.min(bt[0],bt[1])-Math.max(top[0],top[1]));
f.println(k+","+id+","+d.getOpacity()+","+delta+","+(order<b.findDrawableView("Neck").getDrawOrder())+","+(order<b.findDrawableView("Ear_"+side).getDrawOrder())+","+(order>shoulder)+","+(order<shoulder)+","+w*h*1536*1536);
 }}}}}
