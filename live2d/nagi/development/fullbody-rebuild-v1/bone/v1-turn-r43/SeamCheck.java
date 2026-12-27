package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import com.live2d.sdk.cubism.core.*;
public class SeamCheck {
 record Link(CubismDrawableView a,CubismDrawableView b,int i,int j){}
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var moc=CubismMoc.instantiate(Files.readAllBytes(d.resolve("viewer/Nagi.moc3")));var m=moc.instantiateModel();
 var links=new ArrayList<Link>();
 for(String row:Files.readAllLines(d.resolve("seams.csv")).subList(1,Files.readAllLines(d.resolve("seams.csv")).size())){
 var s=row.split(",");links.add(new Link(m.findDrawableView(s[0]),m.findDrawableView("Tip_"+s[0]),2*Integer.parseInt(s[1]),2*Integer.parseInt(s[2])));}
 try(var log=new PrintWriter(d.resolve("seam-check.csv").toFile())){
 log.println("frame,maxPx,mesh");
 for(int i=0;i<=566*8;i++){
 m.findParameterView("ParamBoneFrame").setValue(i/8f);m.update();
 double peak=0;String name="";
 for(var l:links){
 var a=l.a.getVertexPositions();var b=l.b.getVertexPositions();
 double e=Math.hypot(a[l.i]-b[l.j],a[l.i+1]-b[l.j+1])*2048*930/3718;
 if(e>peak){peak=e;name=l.a.getId();}}
 log.println(i/8f+","+peak+","+name);
 }}System.out.println(links.size());}
}
