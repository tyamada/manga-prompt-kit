package fresh;
import java.nio.file.*;
class Alpha {
 public static void main(String[]args)throws Exception{
 var m=Probe.load(Path.of(args[0]));var p=m.findParameterView("ParamBoneFrame");
 int[] times={0,15,54,130,235,315,398,494,504,505,510,535,550,565,566};
 for(int t:times){p.setValue(t);m.update();for(var v:m.getDrawableViews()){
 var id=v.getId().toString();if(!id.startsWith("RestHair_"))continue;
 var xy=v.getVertexPositions();double x=1e5,y=1e5;
 for(int i=0;i<xy.length;i+=2){x=Math.min(x,256+512*xy[i]);y=Math.min(y,512-512*xy[i+1]);}
 System.out.printf("%d,%s,%.3f,%.1f,%.1f%n",t,id,v.getOpacity(),x,y);
 }}
 }
}
