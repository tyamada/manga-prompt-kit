package fresh;
import java.nio.file.*;import java.io.*;import com.live2d.sdk.cubism.core.*;
class Keys46{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var model=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
 try(var log=new PrintWriter(dir.resolve("mid-keys.csv").toFile())){
 log.println("from,previous,next,coverage");
 for(int i=0;i<96;i++){
 model.findParameterView("ParamBoneFrame").setValue(398+i+.5f);model.update();
 float p=i==0?0:model.findDrawableView("Contour45_"+i).getOpacity();
 float q=i==95?0:model.findDrawableView("Contour45_"+(i+1)).getOpacity();
 if(i>0&&Math.abs(p-.9)>.0001||i<95&&Math.abs(q-.54)>.0001)throw new AssertionError(i+" "+p+" "+q);
 log.println(i+","+p+","+q+","+(p+q-p*q));}
 }}}
