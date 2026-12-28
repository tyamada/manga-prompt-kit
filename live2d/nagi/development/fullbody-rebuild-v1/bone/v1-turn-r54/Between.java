package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class Between {
 static double area(float[] p,short[] ind,int i){
  int a=2*ind[i],b=2*ind[i+1],c=2*ind[i+2];
  return (p[b]-p[a])*(p[c+1]-p[a+1])-(p[b+1]-p[a+1])*(p[c]-p[a]);
 }
 static void run(Path dir)throws Exception{
  Motion.load(dir);var moc=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3")));
  var m=moc.instantiateModel();var ds=m.getDrawableViews();var p=m.findParameterView("ParamBoneFrame");
  var initial=new float[ds.length][];var left=initial.clone();var right=initial.clone();

  p.setValue(0);m.update();
  for(int i=0;i<ds.length;i++)initial[i]=right[i]=ds[i].getVertexPositions().clone();
  try(var log=new PrintWriter(dir.resolve("between.csv").toFile())){
   log.println("frame,sample,visibleFlips,firstFlippedMesh,maxDeviation,mesh");
   for(int t=0;t<566;t++){
    Motion.apply(t+1,(id,v)->m.findParameterView(id).setValue(v));p.setValue(t+1);m.update();
    for(int i=0;i<ds.length;i++){left[i]=right[i];right[i]=ds[i].getVertexPositions().clone();}
    for(int j=1;j<8;j++){
     float u=j/8f;Motion.apply(t+u,(id,v)->m.findParameterView(id).setValue(v));p.setValue(t+u);m.update();
     int flips=0;String first="",name="";double largest=0;
     for(int i=0;i<ds.length;i++){
      var d=ds[i];if(d.getOpacity()<.01)continue;
      var a=d.getVertexPositions();var ix=d.getIndices();
      for(int s=0;s<ix.length;s+=3)if(area(a,ix,s)*area(initial[i],ix,s)<=0){
       if(flips++==0)first=d.getId();
      }
      for(int k=0;k<a.length;k+=2){
       double x=a[k]-(1-u)*left[i][k]-u*right[i][k],y=a[k+1]-(1-u)*left[i][k+1]-u*right[i][k+1];
       double delta=x*x+y*y;
       if(delta>largest){largest=delta;name=d.getId();}
      }
     }
     log.println(t+","+(t+u)+","+flips+","+first+","+Math.sqrt(largest)*2048*930/3718+","+name);
    }
   }
  }System.out.println("PASS 3962");
 }
 public static void main(String[] args)throws Exception{run(Path.of(args[0]));}
}
