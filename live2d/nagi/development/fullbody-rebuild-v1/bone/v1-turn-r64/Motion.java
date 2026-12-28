package fresh;
import java.nio.file.*;
import com.live2d.cubism.doc.model.id.*;
class Motion{
 static float[] fine;static String[] ids;static float[][] keys=new float[97][44];
 static void load(Path dir)throws Exception{
 fine=null;if(Files.exists(dir.resolve("offsets.csv"))){fine=new float[11];int n=0;for(var s:Files.readAllLines(dir.resolve("offsets.csv")).subList(1,12))fine[n++]=Float.parseFloat(s.split(",")[1]);}var lines=Files.readAllLines(dir.resolve("curves.csv"));ids=lines.get(0).split(",");
 for(int i=0;i<=96;i++){var a=lines.get(i+1).split(",");for(int j=0;j<44;j++)keys[i][j]=Float.parseFloat(a[j]);}}
 interface SetKey{void put(String id,float value);}
 static void apply(float t,SetKey target){
 float x=Math.min(96,Math.max(0,t-398));int a=(int)x,b=Math.min(96,a+1);
 for(int j=0;j<44;j++){float v=keys[a][j]+(keys[b][j]-keys[a][j])*(x-a);if(fine!=null&&j==0&&a>=80&&a<=85){float u=x-a,h=fine[a*2-160];v=u<=.5f?keys[a][0]+2*u*(h-keys[a][0]):h+(2*u-1)*(keys[b][0]-h);}target.put(ids[j],v); }}
}
