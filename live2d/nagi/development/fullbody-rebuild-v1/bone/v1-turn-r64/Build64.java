package fresh;
import com.live2d.sdk.cubism.core.CubismMoc;
import com.live2d.sdk.cubism.core.CubismDrawableView;
import static java.lang.Math.*;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.param.*;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.texture.modelImage.*;
import com.live2d.cubism.doc.model.extension.textureInput.*;
import com.live2d.graphics3d.type.GVector2;
import com.live2d.graphics3d.editableMesh.GEditableMesh2;
import com.live2d.graphics3d.rendering.RenderType;
import com.live2d.type.*;
import com.live2d.doc.CoordType;
import com.live2d.graphics.CImageResource;
import java.io.*;
import java.util.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.nio.file.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.deformer.*;
class Build64{
 static double fall(double x){return exp(-x*x);}
 static double ramp(double v){v=max(0,min(1,v));return v*v*(3-2*v);}
 static double delta(String id,double k,double x,double y){
 boolean right=id.endsWith("_L");
 double side=right?1:-1;
 double focus=fall((k-128)/5.2);
 double wide=fall((k-144)/9.);
 if(id.contains("Long")){
 double mid=right?546:290;
 double shift=(right?1.85:-3.25)*wide*fall((y-420)/142.);
 double trim=-(x-mid)*.034*wide*fall((y-420)/129.);
 return (shift+trim-(right?1.45:2.3)*focus)*ramp((y-320)/94.)*(1-ramp((y-575)/134.));}
 double edge=ramp((abs(x-390)-117)/47.);
 return edge*ramp((y-185)/86.)*(1-ramp((y-474)/115.))*(-focus*(right?4.8:3.45)+wide*(right?.95:-.18));}
 static double ease(int k){return switch(k){case 184->.28;case 186->.88;case 188->1.57;case 190->1.1;default->0;};}
 static void build(File d)throws Exception{
 var m=CModelSource.Companion.a(new File(d,"../v1-turn-r63/NagiV1R63.cmo3"),false);
 var data=new HashMap<String,double[]>();
 for(String s:Files.readAllLines(d.toPath().resolve("../v1-turn-r63/audit/controls.csv"))){
 var a=s.split(",");if(a[0].equals("mesh"))continue;
 data.put(a[0]+"_"+a[1]+"_"+a[2]+"_"+a[3],new double[]{Double.parseDouble(a[4]),Double.parseDouble(a[5])});}
 try(var log=new PrintWriter(new File(d,"audit/changes.csv"))){
 log.println("id,k,col,row,dxPx");
 for(var w:m.getAllDeformers()){
 String name=w.getId().toString();
 if(name.startsWith("Depth63_")){
 String id=name.substring(8);var forms=((CWarpDeformerSource)w).getKeyforms();
 for(int k=112;k<=160;k+=8){
 var form=forms.get(k/8);var a=form.getPositions().clone();
 String key=id+"_"+k+"_";double span=data.get(key+"2_0")[0]-data.get(key+"0_0")[0];
 for(int i=0;i<3;i++)for(int j=0;j<=6;j++){
 var p=data.get(key+i+"_"+j);double dx=delta(id,k,p[0],p[1]);
 a[6*j+2*i]+=dx/span;
 log.println(id+","+k+","+i+","+j+","+dx);}
 form.setPositions(a);}}
 if(name.startsWith("Root62_Long_")){
 var forms=((CWarpDeformerSource)w).getKeyforms();
 for(int k=105;k<=191;k++){
 var form=forms.get(k);var a=form.getPositions().clone();
 for(int j=0;j<=16;j++)for(int i=0;i<3;i++){
 int z=j*6+2*i;double x=100+a[z]*580,y=30+a[z+1]*540;
 double dx=delta(name,k,x,y)-(i-1)*2.65*fall((k-144)/10.)*ramp(j/4.)*(1-ramp((j-12)/4.));
 dx-=.5*(ease(k-k%2)+ease(k+k%2))*ramp((j-6)/10.);
 a[z]+=dx/580;log.println(name+","+k+","+i+","+j+","+dx);}
 form.setPositions(a);}}}
 for(var mesh:m.getAllArtMeshes()){
 String id=mesh.getId().toString();if(!id.matches("(Tip_)?Hair_Long(Root|Side|Fork)_[RL]"))continue;
 var keys=mesh.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
 double span=data.get(id+"_184_2_0")[0]-data.get(id+"_184_0_0")[0];
 for(int f=0;f<keys.size();f++){
 int k=Math.round((keys.get(f)-398)*2);if(ease(k)==0)continue;
 var form=mesh.getKeyforms().get(f);var v=form.getPositions().clone();
 double dx=-ease(k)*(id.contains("Root")?1.08:.68);
 for(int j=0;j<v.length;j+=2)v[j]+=dx/span;
 form.setPositions(v);log.println(id+","+k+",-1,-1,"+dx);}}
 }
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(d,"NagiV1R64.cmo3"),false))throw new IOException();}
 public static void main(String[]args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}}
