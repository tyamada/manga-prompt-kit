package fresh;
import java.nio.file.*;
import java.io.*;
import java.util.*;
import static java.lang.Math.*;
class Trace{
 public static void main(String[]args)throws Exception{
 var dir=Path.of("../v1-turn-r72");var m=Probe.load(dir);Motion.load(dir);
 var last=new HashMap<String,float[]>();var opacity=new HashMap<String,Float>();
 try(var f=new PrintWriter("meshes.csv")){
 f.println("k,id,alpha,deltaAlpha,movePx,left,right,top,bottom");
 for(int k=0;k<193;k++){
 float t=398+.5f*k;
 Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();
 for(var d:m.getDrawableViews()){
 String id=d.getId();var q=d.getVertexPositions();var p=last.put(id,q.clone());float alpha=d.getOpacity();var old=opacity.put(id,alpha);
 if(alpha<.01&&(old==null||old<.01))continue;
 double l=9999,r=-9999,u=9999,b=-9999,move=0;
 for(int i=0;i<q.length;i+=2){double x=390+1536*q[i],y=1399-1536*q[i+1];l=min(l,x);r=max(r,x);u=min(u,y);b=max(b,y);
 if(p!=null)move=max(move,1536*hypot(p[i]-q[i],p[i+1]-q[i+1]));}
 if(u<510&&b>60)f.printf(Locale.ROOT,"%d,%s,%.3f,%.3f,%.3f,%.2f,%.2f,%.2f,%.2f%n",k,id,alpha,old==null?0:alpha-old,move,l,r,u,b);
 }}}}}
