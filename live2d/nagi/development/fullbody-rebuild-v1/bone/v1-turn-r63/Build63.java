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
class Build63{
 static CModelSource m;
 static File dir;
 static double[] angle=new double[193];
 static int[] bands={135,250,420,600,760,880,925};
 static double[][][] drift=new double[2][193][7],mid=new double[2][193][7];
 static double sat(double v){return max(0,min(1,v));}
 static double smooth(double v){v=sat(v);return v*v*(3-2*v);}
 static double at(double[] row,double y){int j=1;while(j<6&&y>bands[j])j++;
 return row[j-1]+(row[j]-row[j-1])*sat((y-bands[j-1])/(bands[j]-bands[j-1]));}
 static PrintWriter log;
 static HashMap<String,double[]> box=new HashMap<>();
 static double dx(String name,int k,double x,double y){
 int h=name.endsWith("_L")?1:0;double side=h*2-1;
 double s=sin(angle[k]),turn=abs(s)/.61,gain=smooth(min(k,192-k)/15.)*min(1,turn);
 if(name.contains("Long")){
 double val=0,weight=0;
 for(int j=max(0,k-5);j<=min(192,k+5);j++){double w=6-abs(k-j);val+=w*at(drift[h][j],y);weight+=w;}
 double span=at(mid[h][k],y);
 double width=(x-span)*(.072+.026*s*side)*smooth((y-320)/145.)*(1-.62*smooth((y-700)/170.));
 double shift=val/weight*smooth((y-348)/155.);
 double limit=1.24+1.85*(1-smooth((y-410)/115.));
 return gain*limit*tanh((shift*.52+width)/limit)*(1-smooth((y-680)/114.));
 }
 double shoulder=exp(-pow((y-536)/226,2));
 double edge=smooth((abs(x-390)-124)/62.);
 double thick=side*(.35+.75*shoulder)*edge;
 double z=s*(.75+1.45*shoulder);
 double corr=0,sum=0;for(int j=0;j<=32;j++){double w=exp(-pow((j*6-k)/10.,2));corr+=w*edgeShift[h][j];sum+=w;}
 return gain*(.38*(thick+z)+.62*corr/sum)*smooth((y-225)/122.)*(1-smooth((y-480)/112.));
 }
 static void warp(CArtMeshSource d)throws Exception{
 String id=d.getId().toString();var bind=d.getKeyformGridSource().getKeyformBindings().get(0);
 var w=new CWarpDeformerSource(m);String name="Depth63_"+id;
 w.setId(new CDeformerId(name));w.setLocalName(name);w.setTargetDeformerGuid(d.getTargetDeformerGuid());
 int nx=2,ny=6;w.setRow(ny);w.setCol(nx);
 var ids=new ArrayList<CFormGuid>();float[] keys=new float[25];
 for(int f=0;f<=24;f++){
 int k=f*8;keys[f]=398+k*.5f;int n=0;var times=bind.getKeys();
 for(int j=1;j<times.size();j++)if(abs(times.get(j)-keys[f])<abs(times.get(n)-keys[f]))n=j;
 var pos=d.getKeyforms().get(n).getPositions();
 double l=999,r=-999,b=-999,t=999;
 for(int i=0;i<pos.length;i+=2){l=min(l,pos[i]);r=max(r,pos[i]);t=min(t,pos[i+1]);b=max(b,pos[i+1]);}
 var bounds=box.get(k+id);
 if(bounds==null)bounds=box.get("96"+id);
 double sx=(bounds[2]-bounds[0])/(r-l),sy=(bounds[3]-bounds[1])/(b-t);
 var form=new CWarpDeformerForm();var a=new float[2*(nx+1)*(ny+1)];
 for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){
 double u=i/(double)nx,v=j/(double)ny,x=bounds[0]+sx*(u-l),y=bounds[1]+sy*(v-t);
 double delta=dx(id,k,x,y);
 int z=2*(j*(nx+1)+i);a[z]=(float)(u+delta/sx);a[z+1]=(float)v;
 if(!Float.isFinite(a[z]))throw new IOException(id);
 log.printf(Locale.ROOT,"%s,%d,%d,%d,%.3f,%.3f,%.4f%n",id,k,i,j,x,y,delta);}
 form.setPositions(a);form.setGuid(new CFormGuid(UUID.randomUUID()));w.getKeyforms().add(form);form.setup(m,w);ids.add(form.getGuid());}
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var grid=w.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
 m.getRootPart().addChild(w,-1);d.setTargetDeformerGuid(w.getGuid());}
 static double[][] edgeShift=new double[2][33];
 static void run()throws Exception{
 var labels=Files.readAllLines(dir.toPath().resolve("overall.csv"));
 for(int j=0;j<=32;j++){
 String ref=labels.get(6*j+1).split(",")[1];
 var art=ImageIO.read(new File(dir,"../v1-turn-r13/hair-art/"+ref+"-plain.png"));
 var old=ImageIO.read(new File(System.getProperty("prior"),"ZoomHair"+(398+j*3)+".png"));
 for(int side=0;side<2;side++){
 double sum=0,count=0;
 for(int y=267;y<=490;y++){
 int p=-1,q=-1;
 for(int a=60;a<254;a++){int x=side==0?a:779-a;
 if(p<0&&Audit.hair(art.getRGB(x,y)))p=x;
 if(q<0&&Audit.hair(old.getRGB(x,y)))q=x;}
 if(q>=0&&p>=0&&abs(p-q)<30){sum+=max(-5,min(5,p-q));count++;}}
 edgeShift[side][j]=sum/max(1,count);}}
 var angles=Files.readAllLines(dir.toPath().resolve("../../skeleton/turn-v3/angles.csv"));
 for(int f=0;f<97;f++){angle[f*2]=toRadians(Double.parseDouble(angles.get(f+1).split(",")[3]));if(f>0)angle[2*f-1]=(angle[2*f]+angle[2*f-2])/2;}
 for(String s:Files.readAllLines(dir.toPath().resolve("../v1-turn-r62-views/tips.csv"))){
 var a=s.split(",");if(!a[1].equals("bend"))continue;int k=Integer.parseInt(a[0]),h=Integer.parseInt(a[2]),j=Arrays.binarySearch(bands,Integer.parseInt(a[3]));
 if(a[6].isEmpty())continue;double base=Double.parseDouble(a[6]);mid[h][k][j]=base;
 if(!a[4].isEmpty())drift[h][k][j]=max(-24,min(24,Double.parseDouble(a[4])-base));}
 for(String s:Files.readAllLines(dir.toPath().resolve("../v1-turn-r62/audit/layers.csv"))){
 var a=s.split(",");if(a[0].equals("k"))continue;double[] p=new double[4];for(int j=0;j<4;j++)p[j]=Double.parseDouble(a[j+4]);box.put(a[0]+a[2],p);}
 m=CModelSource.Companion.a(new File(dir,"../v1-turn-r62/NagiV1R62.cmo3"),false);
 log=new PrintWriter(new File(dir,"audit/controls.csv"));log.println("mesh,k,col,row,x,y,delta");
 for(var d:new ArrayList<>(m.getAllArtMeshes())){
 String id=d.getId().toString();
 if(id.matches("(Tip_)?Hair_(BackCore|BackInner|SideBack|BackWisp|LongRoot|LongSide|LongFork)_[RL]"))warp(d);
 if(id.equals("Inner60_Back"))for(int k=0;k<=192;k++){
 var form=d.getKeyforms().get(k+1);var a=form.getPositions().clone();
 for(int i=0;i<a.length;i+=2){double x=390+(a[i]-1024)*.75,y=a[i+1]*.75-90;
 a[i]+=dx(x<390?"Back_R":"Back_L",k,x,y)/.75;}
 form.setPositions(a);}
 if(id.matches("(Tip_)?Hair_LongRoot_[RL]")){
 var keys=d.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
 for(int i=0;i<keys.size();i++){float t=keys.get(i);if(t>398&&t<494)d.getKeyforms().get(i).setDrawOrder(id.endsWith("_L")?520:521);}
 }}
 for(var w:m.getAllDeformers())if(w.getId().toString().startsWith("Root62_Long_")){
 var forms=((CWarpDeformerSource)w).getKeyforms();
 for(int k=0;k<=192;k++){var form=forms.get(k);var a=form.getPositions().clone();
 for(int j=0;j<=16;j++)for(int i=0;i<3;i++){
 int z=j*6+2*i;double x=100+580*a[z]+18*sin(angle[k]),y=30+540*a[z+1];
 double amount=(i-1)*2.8*abs(sin(angle[k]))*smooth(j/5.)*(1-smooth((j-12)/4.));
 a[z]+=(amount+dx(w.getId().toString(),k,x,y))/580;}
 form.setPositions(a);}}
 log.close();m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R63.cmo3"),false))throw new IOException();}
 public static void main(String[]args){try{dir=new File(args[0]);run();System.exit(0);}catch(Throwable err){err.printStackTrace();System.exit(1);}}
}
