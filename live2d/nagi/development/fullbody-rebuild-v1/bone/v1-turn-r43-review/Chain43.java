package fresh;
import com.live2d.cubism.doc.model.*;import java.io.*;
public class Chain43 {
public static void main(String[] args){try{
 var m=CModelSource.Companion.a(new File(args[0],"NagiBoneAutoV1.cmo3"),false);
 try(var out=new PrintWriter("chain.csv")){
 out.println("mesh,nearestFirst");
 for(var mesh:m.getAllArtMeshes()){
 var id=mesh.getId().toString();if(!id.matches("(Tip_)?Hair_(Short|Temple|Bang|Back|SideBack|Long|Refine).*|Edge43_.*"))continue;
 var g=mesh.getTargetDeformerGuid();out.print(id+",");
 for(int i=0;i<15;i++){var p=m.getDeformerSource(g);if(p==null)break;out.print(p.getId()+"("+p.getClass().getSimpleName()+") ");g=p.getTargetDeformerGuid();}out.println();
 }} System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
