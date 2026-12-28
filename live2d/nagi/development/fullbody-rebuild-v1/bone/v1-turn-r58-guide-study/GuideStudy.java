package fresh;
import java.nio.file.*;
import java.io.*;
import javax.imageio.ImageIO;
import java.util.*;
class GuideStudy extends Shape {
 public static void main(String[] args)throws Exception{
  var base=Path.of(args[0]);var dir=base.resolve("../v1-turn-r58");
  Motion.load(dir);var model=Probe.load(dir);
  tex=ImageIO.read(dir.resolve("viewer/atlas.png").toFile()).getRGB(0,0,W0,W0,null,0,W0);
  Map<String,List<Point>> tracks=new LinkedHashMap<>();
  try(var file=new PrintWriter(base.resolve("samples.js").toFile())){
   file.println("const scans={");
   for(var mesh:model.getDrawableViews()){
    var id=mesh.getId();if(!id.matches("Hair_(Bang|Short|Temple|Long).*"))continue;
    file.println("\""+id+"\":[");
    for(int k=0;k<=192;k++){
     float f=398+.5f*k;
     Motion.apply(f,(key,val)->model.findParameterView(key).setValue(val));
     model.findParameterView("ParamBoneFrame").setValue(f);model.update();
     file.print("["+Math.round(1000*mesh.getOpacity()));
     for(var part:List.of(mesh,model.findDrawableView("Tip_"+id))){
      var p=profile(tracks.computeIfAbsent(part.getId(),u->track(part)),part.getVertexPositions());
      file.print(",[");
      for(int i=0;i<p.length;i+=6){
       file.print("[");
       for(int j=i;j<i+6;j++)file.print(Math.round(10*p[j])+",");
       file.print("],");
      }
      file.print("]");
     }
     file.println("],");
    }
    file.println("],");
   }
   file.println("};");
  }
 }
}
