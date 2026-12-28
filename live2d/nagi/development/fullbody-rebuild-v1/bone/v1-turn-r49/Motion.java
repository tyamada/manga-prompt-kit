package fresh;
import java.nio.file.*;
import com.live2d.cubism.doc.model.id.*;
class Motion{
 static String[] ids;static float[][] keys=new float[97][44];
 static void load(Path dir)throws Exception{
 var lines=Files.readAllLines(dir.resolve("curves.csv"));ids=lines.get(0).split(",");
 for(int i=0;i<=96;i++){var a=lines.get(i+1).split(",");for(int j=0;j<44;j++)keys[i][j]=Float.parseFloat(a[j]);}}
 interface SetKey{void put(String id,float value);}
 static void apply(float t,SetKey target){
 float x=Math.min(96,Math.max(0,t-398));int a=(int)x,b=Math.min(96,a+1);
 for(int j=0;j<44;j++)target.put(ids[j],keys[a][j]+(keys[b][j]-keys[a][j])*(x-a));}
}
