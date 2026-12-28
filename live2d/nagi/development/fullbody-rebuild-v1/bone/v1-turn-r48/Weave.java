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

public class Weave extends Fringe {
 static File dir;
 static int[] times=new int[35];
 static final int Y0=156,H0=151;
 static final String[] locks={"OuterL","InnerL","Center","FineR"};
 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+137)/.75);}
 static double smooth(double x){x=sat(x);return x*x*(3-2*x);}
 static int cut(int i,int b){
 int[] q=marks[i];
 return b==0?q[0]-49:b==4?q[3]+51:(q[b-1]+q[b])/2;
 }
 static double balance(int i){
 if(i==0||i==34)return 0;
 double next=(marks[i+1][2]-marks[i][2])/(double)(times[i+1]-times[i]);
 double last=(marks[i][2]-marks[i-1][2])/(double)(times[i]-times[i-1]);
 return max(-2.7,min(2.7,.28*(next-last)));
 }
 static double map(int i,int j,int k,double x,double y){
 int l=cut(i,k),r=cut(i,k+1),c=marks[i][k];
 double a=x<=c?(x-c)/(c-l):(x-c)/(r-c);
 double goal=marks[j][k]+a*(a<=0?marks[j][k]-cut(j,k):cut(j,k+1)-marks[j][k]);
 return goal;
 }
 static boolean dark(int c){return (c>>16&255)<151;}
 static double support(BufferedImage art,int x,int y,double slope){
 int ok=0;
 for(int v=3;v<=15;v++){
 int p=(int)round(x+v*slope);
 boolean exists=false;
 for(int j=-1;j<=1;j++)if(dark(art.getRGB(p+j,y-v)))exists=true;
 if(exists)ok++;}
 return smooth((ok-9)/4.);}
 static BufferedImage texture(BufferedImage art,int i,int k,int left,int w){
 int[] q=marks[i];var im=new BufferedImage(w,H0,2);
 for(int v=0;v<H0;v++)for(int u=0;u<w;u++){
 int y=Y0+v,x=left+u;int c=art.getRGB(x,y);
 double a=smooth(v/38.)*smooth((x-cut(i,0))/20.)*smooth((cut(i,4)-x)/19.);
 // Exclude eyelids. The larger central tuft reaches lower than either side.
 double mid=q[2]-.25*(y-222);
 double depth=smooth((35-abs(x-mid))/14.);
 double stop=266+depth*39;
 if(y>=210){
 // Reject horizontal strokes unless supported by hair above.
 double continuity=max(support(art,x,y,.05),max(support(art,x,y,.35),support(art,x,y,.68)));
 int r=c>>16&255;
 double hairWeight=smooth((200-r)/100.)*continuity;
 if(y>218){
 int n=0;
 for(int v2=1;v2<=8;v2++)if(dark(art.getRGB(x,y-v2))||dark(art.getRGB(x-1,y-v2))||dark(art.getRGB(x+1,y-v2)))n++;
 if(y<259)hairWeight*=smooth((n-4)/4.);
 if(y>=254&&r<53&&n<7)hairWeight=0;
 }
 if(y>265&&abs(x-mid)>26)hairWeight*=smooth((279-y)/13.);
 double dx=x-q[2],side=abs(dx);
 int skin=mix(0xffdfd2,0xf9d6ca,smooth((y-210)/58.));
 // Keep the brow on the existing model's arc where the lock uncovers skin.
 double arc=243.5+6*smooth((66-side)/35.);
 double ink=smooth((2.8-abs(y-arc))/1.8)*smooth((side-19)/12.);
 int backing=mix(skin,0x362c36,ink);
 if(r>181&&y<223)backing=mix(c,backing,smooth((y-210)/13.));
 if(y>252)backing=mix(backing,0xffdfd2,smooth((y-252)/13.));
 int shade=r<108?c:mix(0x35324a,c,.33);
 if(continuity>.8&&r<185&&r>110)shade=0x4c465d;
 c=mix(backing,shade,hairWeight);
 // Remove the skin backing above the eyelid, retaining the tapered end.
 double protect=smooth((y-254)/14.)*smooth((abs(x-mid)-20)/14.);
 a*=1-protect*(1-hairWeight);
 if(y>262&&abs(x-mid)<32)a*=max(hairWeight,smooth((30-abs(x-mid))/13.));
 }

 a*=smooth((stop-y)/9.);
 if(k>0)a*=smooth((u+.5)/5.);
 if(k<3)a*=smooth((w-u-.5)/5.);
 im.setRGB(u,v,(int)round(a*255)<<24|(c&0xffffff));
 }
 var clean=new BufferedImage(w,H0,2);
 for(int v=0;v<H0;v++)for(int u=0;u<w;u++){
 int c=im.getRGB(u,v);if(u>0&&u<w-1&&v>52&&v<H0-1&&(c>>>24)>100){
 int rgb=0,n=0;for(int p=-1;p<=1;p++)for(int j=-1;j<=1;j++){
 int near=im.getRGB(u+p,v+j);if((near>>>24)>95)rgb=mix(rgb,near,1./++n);}
 if(n>3)c=(c&0xff000000)|mix(c,rgb,.39);}
 clean.setRGB(u,v,c);}
 return clean;}
 static void build()throws Exception{
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=0,j=0;i<=96;i++)if(rows.get(i+1).endsWith(",0"))times[j++]=i;
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r47/NagiBoneV1R47.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 try(var out=new PrintWriter(new File(dir,"parts.csv"))){
 out.println("part,ref,frame,start,end,x,width");
 for(int i=1;i<34;i++){
 String ref=rows.get(times[i]+1).split(",")[2];
 var art=ImageIO.read(new File(dir,"../v1-turn-r13/hair-art/"+ref+"-plain.png"));
 for(int k:new int[]{3,0,1,2}){
 String name="Fringe48_"+locks[k]+"_"+times[i];
 int x=cut(i,k)-5,y=Y0,w=cut(i,k+1)+5-x,h=H0,nx=4,ny=6;
 var img=texture(art,i,k,x,w);
 out.println(name+","+ref+","+times[i]+","+times[i-1]+","+times[i+1]+","+x+","+w);
 var d=new CArtMeshSource(m);d.setId(new CDrawableId(name));d.setLocalName(name);d.setCulling(false);

 float[] xy=new float[(nx+1)*(ny+1)*2],uv=xy.clone(),pos=xy.clone();int[] tri=new int[nx*ny*6];int z=0;
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 int ix=b*(nx+1)+a,j=ix*2;uv[j]=a/(float)nx;uv[j+1]=b/(float)ny;
 xy[j]=pos[j]=cx(x+w*uv[j]);xy[j+1]=pos[j+1]=cy(y+h*uv[j+1]);

 if(a<nx&&b<ny)for(int corner:new int[]{0,1,nx+2,0,nx+2,nx+1})tri[z++]=ix+corner;}
 var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),tri,CoordType.Companion.c());
 d.setPositions(xy.clone());d.setIndices(tri);d.setUvs(uv.clone());var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
 edit.setEditableMesh(ed);d.addExtension(edit,-1);
 var image=CModelImage.Companion.a(m,name,new CImageResource(img,false),name,new CModelImageGuid(UUID.randomUUID()));
 var ext=new CTextureInputExtension(d);d.addExtension(ext,-1);var input=new CTextureInput_ModelImage(ext,image);
 var mat=new CAffine();mat.translate(cx(x),cy(y));mat.scale(1/.75,1/.75);input.setOptionalTransformOnCanvas(mat);
 ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();



 var ids=new ArrayList<CFormGuid>();
 float[] keys=new float[i==33?6:5];
 for(int s=0;s<keys.length;s++){
 int j=i+Integer.signum(s-2);
 double amount=i==33&&s>=4?(s==4?.75:1):abs(s-2)/2.;
 keys[s]=(float)(398+times[i]+amount*(times[j]-times[i]));
 float[] shape=xy.clone();
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 int u=2*(b*(nx+1)+a);double px=x+w*uv[u],py=y+h*uv[u+1];
 double travel=amount;
 if(i==33&&s==3)travel=.48;
 double offset=(1-travel)*balance(i)+travel*balance(j);
 shape[u]=cx(px+travel*(map(i,j,k,px,py)-px)+offset);
 }
 float opacity=new float[]{0,.64f,1,.94f,0,0}[s];
 if(s==1&&i==1)opacity=.62f;
 if(i==33&&s>=3)opacity=s==3?.98f:s==4?.80f:0;
 var f=new CArtMeshForm(d,760+i*4+k,opacity,shape,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 var grid=d.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
 m.getRootPart().addChild(d,-1);
 }}}
 m.setup();if(!m.saveModel(new File(dir,"NagiV1R48.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
