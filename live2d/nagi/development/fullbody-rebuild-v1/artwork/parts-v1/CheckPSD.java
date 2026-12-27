package fresh;
import java.io.*;
import com.live2d.graphics.psd.CPsdDocument;
public class CheckPSD {
 public static void main(String[] args){
  try{
   for(String name:new String[]{"Nagi-Original-v1.psd","Nagi-Parts-v1.psd"}){
    var d=CPsdDocument.a.a(new File(args[0],name),false,false);
    var ls=d.h();
    var entries=java.nio.file.Files.readAllLines(new File(args[0],"manifest.csv").toPath()).stream()
      .skip(1).filter(row->name.contains("Parts")||row.contains(",original,")).map(row->row.split(",")[1]).toList();
    if(d.f()!=640||d.g()!=1024||ls.length!=entries.size())throw new IOException(name);
    for(int i=0;i<ls.length;i++)if(!ls[i].k().equals(entries.get(i)))throw new IOException(ls[i].k());
    System.out.println(name+" "+d.f()+" x "+d.g()+" layers "+ls.length+" names and stack OK");
   }
   System.exit(0);
  }catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
}
