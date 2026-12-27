package testhair;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.graphics3d.rendering.RenderType;
import com.live2d.type.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.*;
import java.awt.image.*;
import java.util.*;
class Test extends Motion{
 static void run(int i)throws Exception{
 dir=new File(dirs[i]);
 var m=CModelSource.Companion.a(new File(dir,"Nagi.cmo3"),false);
 var model=m.createModelInstance(RenderType.NORMAL);var ps=model.getParameterSet();
 var moc=com.live2d.sdk.cubism.core.CubismMoc.instantiate(Files.readAllBytes(new File(dir,"Nagi.moc3").toPath()));
 var obj=moc.instantiateModel();var info=obj.getCanvasInfo();float[] o=info.getOriginInPixels();float scale=info.getPixelsPerUnit();
 var side=obj.findDrawableView("side");
 System.out.println("View "+dir+" "+Arrays.toString(o)+" "+scale+" vertices="+side.getVertexCount()+" parent="+side.getParentDeformerIndex());
 var output=new File(System.getProperty("tempDir"),dirs[i]);output.mkdirs();
 float[] rest=null;
 try(var log=new PrintWriter(new File(dir,"samples.csv"))){
 log.println("swing,temple,maxDelta,flips,rootX,earX,tipX,maxShift");
 for(int mode=0;mode<3;mode++)for(int value:new int[]{0,-4,-3,-2,-1,1,2,3,4}){
 if(mode!=0&&value==0)continue;
 int s=mode==1?0:value,h=mode==0?0:value;
 for(String id:new String[]{"ParamSwing","ParamTemple"}){
 int v=id.equals("ParamSwing")?s:h;
 obj.findParameterView(id).setValue(v);ps.setValue(new CParameterId(id),v);
 for(var p:m.getAllParameters())if(p.getId().toString().equals(id))p.setDefaultValue(v);}
 obj.update();
 var a=m.createModelInstance(RenderType.NORMAL);double delta=0;
 for(var mesh:a.getAllArtMeshes()){
 var v=mesh.getCalculatedForm().getPositions();var w=obj.findDrawableView(mesh.getId().toString()).getVertexPositions();
 for(int k=0;k<v.length;k++)delta=Math.max(delta,Math.abs(v[k]-o[k%2]-w[k]*scale*(k%2==0?1:-1)));}
 a.dispose();
 var w=side.getVertexPositions().clone();
 for(int k=0;k<w.length;k++)w[k]=o[k%2]+w[k]*scale*(k%2==0?1:-1);
 if(rest==null)rest=w.clone();
 double peak=0;double[] dx=new double[3];double[] dist={999,999,999};
 for(int k=0;k<w.length;k+=2){
 peak=Math.max(peak,Math.hypot(w[k]-rest[k],w[k+1]-rest[k+1]));
 for(int u=0;u<3;u++){double d=Math.hypot(rest[k]-320,rest[k+1]-new int[]{100,168,340}[u]);if(d<dist[u]){dist[u]=d;dx[u]=w[k]-rest[k];}}}
 int flips=0;var tri=side.getIndices();
 for(int k=0;k<tri.length;k+=3){int l=2*tri[k],r=2*tri[k+1],b=2*tri[k+2];if(((w[r]-w[l])*(w[b+1]-w[l+1])-(w[b]-w[l])*(w[r+1]-w[l+1]))*((rest[r]-rest[l])*(rest[b+1]-rest[l+1])-(rest[b]-rest[l])*(rest[r+1]-rest[l+1]))<=0)flips++;}
 String key=mode+"_"+value;
 var im=m.getRenderedImage(640,1024,ps,new CColor(0,0,0,0),unused->kotlin.Unit.INSTANCE).getJBufferedImage();
 ImageIO.write(im,"png",new File(output,key+".png"));
 try(var buf=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(new File(output,key+".bin"))))){
 buf.writeInt(w.length);for(float v:w)buf.writeFloat(v);buf.writeInt(tri.length);for(short v:tri)buf.writeShort(v);}
 log.println(s+","+h+","+delta+","+flips+","+dx[0]+","+dx[1]+","+dx[2]+","+peak);
 }
 }
 model.dispose();
 }
 public static void main(String[] args){try{for(String a:args)run(Integer.parseInt(a));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
