package fresh;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import java.io.*;
class Front extends Baseline {
 public static void main(String[]args)throws Exception{
 Path dir=Path.of(args[0]);tex=ImageIO.read(dir.resolve("viewer/atlas.png").toFile()).getRGB(0,0,W0,W0,null,0,W0);
 try(var out=new PrintWriter(dir.resolve("front.csv").toFile())){
 out.println("version,half,sec,opacityWeightedX,step,opacity80,opacity83,opacity86");
 for(int version:new int[]{51,52}){
 Path root=version==51?dir.resolve("../v1-turn-r51"):dir;
 var m=Probe.load(root);Motion.load(root);
 double last=-1;
 for(int k=154;k<=178;k++){
 float t=398+k*.5f;m.findParameterView("ParamBoneFrame").setValue(t);Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.update();
 var bs=new BitSet();double sx=0,n=0;var a=new float[3];
 for(var d:m.getDrawableViews())if(d.getId().startsWith("Fringe48_FineR_")){
 int ref=Integer.parseInt(d.getId().split("_")[2]);if(ref==80||ref==83||ref==86)a[(ref-80)/3]=d.getOpacity();
 bs.clear();mask(d,bs);
 for(int i=bs.nextSetBit(0);i>=0;i=bs.nextSetBit(i+1)){sx+=d.getOpacity()*(i%W);n+=d.getOpacity();}}
 out.println(version+","+k+","+k/60.+","+sx/n+","+(last<0?"":sx/n-last)+","+a[0]+","+a[1]+","+a[2]);last=sx/n;
 }}}}
}
