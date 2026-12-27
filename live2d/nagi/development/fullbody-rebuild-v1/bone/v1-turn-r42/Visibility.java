package fresh;
import java.io.*;
import java.nio.file.*;
import com.live2d.sdk.cubism.core.*;
class Visibility{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var m=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
 try(var out=new PrintWriter(dir.resolve("opacity.csv").toFile())){
 out.println("frame,id,opacity");
 for(int i=0;i<97;i++){
 m.findParameterView("ParamBoneFrame").setValue(398+i);m.update();
 for(var d:m.getDrawableViews())if(d.getId().matches(".*(Bang|Short|Temple|Crown|Part40_|Join41_|Lock39_|Edge42_).*"))out.println(i+","+d.getId()+","+d.getOpacity());
 }}}
}
