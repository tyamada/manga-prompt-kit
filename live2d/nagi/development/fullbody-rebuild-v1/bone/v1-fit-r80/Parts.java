package fresh;
import java.nio.file.*;
class Parts{
 public static void main(String[] args)throws Exception{
 var m=Probe.load(Path.of(args[0],"../v1-fit-r79"));
 for(int t:new int[]{130,137,140,141,142,145,151,157}){
 m.findParameterView("ParamBoneFrame").setValue(t);m.update();
 for(var d:m.getDrawableViews()){
 String id=d.getId().toString();if(d.getOpacity()<.01||!id.matches(".*(Arm|Shoulder|Sleeve|Elbow|Forearm|Cuff|Wrist|Palm_.*_DIP|HandBack).*"))continue;
 double x=999,y=x,X=0,Y=0;var p=d.getVertexPositions();for(int i=0;i<p.length;i+=2){double a=256+p[i]*512,b=512-p[i+1]*512;x=Math.min(x,a);y=Math.min(y,b);X=Math.max(X,a);Y=Math.max(Y,b);}
 System.out.printf("%d %s %.0f %.0f %.0f %.0f%n",t,id,x,y,X,Y);
 }
 }
 }
}
