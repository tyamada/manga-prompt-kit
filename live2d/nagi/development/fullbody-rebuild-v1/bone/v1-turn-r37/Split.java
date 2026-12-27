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
public class Split{
 static CModelSource m;static CParameterGuid guid;
 static float[] keys=new float[524];
 static void bind(Object grid,List<CFormGuid> ids)throws Exception{
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);}
 static CRotationDeformerSource rot(String n,CDeformerGuid parent){
 var r=new CRotationDeformerSource(m);r.setId(new CDeformerId(n));r.setLocalName(n);r.setTargetDeformerGuid(parent);
 r.setCircleRadiusOnCanvas(10);r.setHandleLengthOnCanvas(22);return r;}
 static void key(CRotationDeformerSource r,float x,float y,double angle,List<CFormGuid> ids){
 var f=new CRotationDeformerForm();f.setOriginX(x);f.setOriginY(y);f.setScale(1);f.setAngle((float)angle);
 r.getKeyforms().add(f);f.setGuid(new CFormGuid(UUID.randomUUID()));f.setup(m,r);ids.add(f.getGuid());}
 static class Half{
 LinkedHashMap<Integer,Integer> map=new LinkedHashMap<>();ArrayList<Integer> tri=new ArrayList<>();
 void insert(int v){tri.add(map.computeIfAbsent(v,k->map.size()));}
 float[] take(float[] p){float[] q=new float[map.size()*2];map.forEach((v,i)->{q[2*i]=p[2*v];q[2*i+1]=p[2*v+1];});return q;}
 void mesh(CArtMeshSource d,float[] p,float[] uv,boolean fresh){
 int[] ind=tri.stream().mapToInt(i->i).toArray();var xy=take(p);
 d.setPositions(xy);d.setIndices(ind);d.setUvs(take(uv));
 var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),ind,CoordType.Companion.c());
 if(fresh){var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
 edit.setEditableMesh(ed);d.addExtension(edit,-1);}else d.getEditableMeshExtension().setEditableMesh(ed);}
 }
 static void run(File dir)throws Exception{
 m=CModelSource.Companion.a(new File(dir,"../v1-turn-r35/NagiBoneAutoV1.cmo3"),false);
 guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 int k=0;for(int t=0;t<567;t++)if(t==0||t>=14&&t<=96||t>=105&&t<=189||t>=198&&t<=278||t>=287&&t<=390||t>=397)keys[k++]=t;
 if(k!=524)throw new Error(""+k);
 var rows=Files.readAllLines(new File(dir,"bones.csv").toPath());
 try(var out=new PrintWriter(new File(dir,"split.csv"));var seam=new PrintWriter(new File(dir,"seams.csv"))){
 out.println("mesh,upperTriangles,tipTriangles,seamVertices,upperMaxDeg,tipMaxDeg");seam.println("mesh,upperIndex,tipIndex");
 for(int off=1;off<rows.size();off+=567){
 String n=rows.get(off).split(",")[0];var d=(CArtMeshSource)m.getArtMeshSource(new CDrawableId(n));
 var p=d.getPositions().clone();var uv=d.getUvs().clone();var ind=d.getIndices().clone();
 var up=new Half();var lo=new Half();
 double min=1e9,max=-1e9;for(int i=1;i<p.length;i+=2){min=min(min,p[i]);max=max(max,p[i]);}
 var centers=new double[ind.length/3];for(int i=0;i<ind.length;i++)centers[i/3]+=p[2*ind[i]+1]/3.;
 boolean shortLock=n.startsWith("Hair_Short");
 double split=(min+max)/2;
 if(shortLock){
 // Separate the root overlap, the strand in front of the ear and its free end.
 double fraction=n.contains("Root")?.68:n.contains("Ear")?.63:.39;
 split=min+(max-min)*fraction;
 }
 if(Arrays.stream(centers).min().getAsDouble()>=split||Arrays.stream(centers).max().getAsDouble()<=split)split=Arrays.stream(centers).average().getAsDouble();
 for(int i=0;i<ind.length;i++)(centers[i/3]<split?up:lo).insert(ind[i]);
 var joint=new HashSet<>(up.map.keySet());joint.retainAll(lo.map.keySet());
 System.out.println(n+" "+joint.size()+" "+d.getKeyforms().size());
 if(up.tri.isEmpty()||lo.tri.isEmpty()||d.getKeyforms().size()!=524)throw new Error(n);
 for(int v:joint)seam.println(n+","+up.map.get(v)+","+lo.map.get(v));
 var a=rot((shortLock?"H37_Base_":"H36_Base_")+n,d.getTargetDeformerGuid());var b=rot((shortLock?"H37_Tip_":"H36_Tip_")+n,a.getGuid());
 var tip=new CArtMeshSource(m);String id="Tip_"+n;tip.setId(new CDrawableId(id));tip.setLocalName(id);tip.setCulling(false);
 lo.mesh(tip,p,uv,true);
 var src=d.getTextureInputExtension().getModelImageInput();var raw=src.getModelImage().getFilteredImage().getImage().getJBufferedImage();
 int w=raw.getWidth(),h=raw.getHeight();var img=new BufferedImage(w,h,2);img.setRGB(0,0,w,h,raw.getRGB(0,0,w,h,null,0,w),0,w);
 var im=CModelImage.Companion.a(m,id,new CImageResource(img,false),id,new CModelImageGuid(UUID.randomUUID()));
 var ext=new CTextureInputExtension(tip);tip.addExtension(ext,-1);var input=new CTextureInput_ModelImage(ext,im);
 input.setOptionalTransformOnCanvas(new CAffine(src.getOptionalTransformOnCanvas()));ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 var one=new ArrayList<CFormGuid>();var two=new ArrayList<CFormGuid>();var ids=new ArrayList<CFormGuid>();
 double peak=0,peak2=0;
 for(int i=0;i<keys.length;i++){
 var r=rows.get(off+(int)keys[i]).split(",");double u=Double.parseDouble(r[11]),v=Double.parseDouble(r[12]);
 var old=d.getKeyforms().get(i);float[] q=old.getPositions();
 float x=0,y=0;for(int j:joint){x+=q[2*j]/joint.size();y+=q[2*j+1]/joint.size();}
 if(joint.isEmpty()){for(int j:lo.map.keySet()){x+=q[2*j]/lo.map.size();y+=q[2*j+1]/lo.map.size();}}double alpha=.16*tanh(u/18),beta=.32*tanh((v-u*.55)/18);
 if(shortLock){
 double base=n.contains("Root")?.28:n.contains("Ear")?.20:.17;
 alpha=base*tanh(u/12);
 beta=.32*tanh(v/14)-alpha;
 }
 peak=max(peak,abs(alpha));peak2=max(peak2,abs(beta));
 key(a,0,0,alpha,one);key(b,x,y,beta,two);
 float[] z=lo.take(q);
 for(int j:lo.map.keySet()){
 int l=lo.map.get(j)*2;double dx=z[l]-x,dy=z[l+1]-y;
 double turn=joint.contains(j)?toRadians(beta):0;
 z[l]=(float)(dx*cos(turn)+dy*sin(turn));z[l+1]=(float)(dy*cos(turn)-dx*sin(turn));}
 var f=new CArtMeshForm(tip,old.getDrawOrder(),old.getOpacity(),z,CoordType.Companion.b());
 f.setMultiplyColor(old.getMultiplyColor());f.setScreenColor(old.getScreenColor());
 f.setGuid(new CFormGuid(UUID.randomUUID()));tip.getKeyforms().add(f);f.setup(m,tip);ids.add(f.getGuid());
 old.setPositions(up.take(q));}
 up.mesh(d,p,uv,false);d.getTextureInputExtension().updateArtMeshSourceUvs();
 for(var rr:List.of(a,b)){bind(rr.getKeyformGridSource(),rr==a?one:two);m.getRootPart().addChild(rr,-1);}
 d.setTargetDeformerGuid(a.getGuid());tip.setTargetDeformerGuid(b.getGuid());bind(tip.getKeyformGridSource(),ids);m.getRootPart().addChild(tip,-1);
 out.println(n+","+up.tri.size()/3+","+lo.tri.size()/3+","+joint.size()+","+peak+","+peak2);
 }}
 m.setup();if(!m.saveModel(new File(dir,"NagiBoneAutoV1.cmo3"),false))throw new IOException();}
 public static void main(String[] args){try{run(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
