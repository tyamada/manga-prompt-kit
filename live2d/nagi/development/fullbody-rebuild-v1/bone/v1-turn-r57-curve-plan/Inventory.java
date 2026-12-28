package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
class Inventory {
 public static void main(String[] args)throws Exception{
 var src=Path.of(args[0]);var m=Probe.load(src);Motion.load(src);
 var names=new TreeSet<String>();
 for(var d:m.getDrawableViews())if(d.getId().matches("Hair_(Bang|Short|Temple|Long).*"))names.add(d.getId());
 try(var out=new PrintWriter(src.resolve("../v1-turn-r57-curve-plan/meshes.csv").toFile())){
 out.println("mesh,bodyVertices,tipVertices,bodyTriangles,tipTriangles,bodyVisible,tipVisible,bothVisible");
 for(var n:names){
 var b=m.findDrawableView(n);var t=m.findDrawableView("Tip_"+n);int body=0,tip=0,both=0;
 for(int k=0;k<193;k++){
 float f=398+k*.5f;Motion.apply(f,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(f);m.update();
 boolean x=b.getOpacity()>.001,y=t.getOpacity()>.001;if(x)body++;if(y)tip++;if(x&&y)both++;}
 out.printf("%s,%d,%d,%d,%d,%d,%d,%d%n",n,b.getVertexPositions().length/2,t.getVertexPositions().length/2,b.getIndices().length/3,t.getIndices().length/3,body,tip,both);
 }}}
}
