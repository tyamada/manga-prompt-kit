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

public class Refine extends Audit {
 record Node(double x,double y,double[] dx,double[] dy){}
 static List<Node> nodes=new ArrayList<>();
 static double[] field(double x,double y,double sigma){
 double[] f=new double[194];double sum=0;
 for(Node q:nodes){
 double w=1/(1+(pow(x-q.x,2)+pow(y-q.y,2))/(sigma*sigma));w=w*w*w;
 sum+=w;
 for(int i=0;i<97;i++){f[2*i]+=w*q.dx[i];f[2*i+1]+=w*q.dy[i];}
 }
 for(int i=0;i<194;i++)f[i]/=sum;
 return f;}
 static void bind(CModelSource m,Object grid,CParameterGuid guid,List<CFormGuid> ids)throws Exception{
 float[] keys=new float[97];for(int i=0;i<97;i++)keys[i]=398+i;
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);}
 static File dir;
 static int[][] art=new int[97][],live=new int[97][];
 static boolean[][] ha=new boolean[97][],hb=new boolean[97][];
 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+137)/.75);}
 static double X(double p){return 390+p*1536;}
 static double Y(double p){return 1399-p*1536;}
 static int[][] jobs={
 {64,67,110,147,462,431,7},{64,550,130,156,427,431,7},
 {64,106,518,143,84,476,6},{64,538,510,139,92,476,6},
 {17,378,110,106,145,568,6},{17,246,155,100,100,568,6},
 {35,243,147,203,126,568,6},{35,449,280,91,125,560,5},{35,194,723,130,168,534,5},
 {50,184,475,126,458,425,5},{50,465,449,134,480,425,5}};
 static double strength(int i,int t,int span){
 double u=abs(i-t)/(double)span;return u>=1?0:.5+.5*cos(PI*u);}
 static double[] interp(double[][] path,int nx,int ny,double a,double b,int i){
 double u=min(nx-.00001,a*nx),v=min(ny-.00001,b*ny);int l=(int)v*(nx+1)+(int)u;u-=floor(u);v-=floor(v);int z=l+nx+1;double[] r=new double[2];
 for(int j=0;j<2;j++){int p=2*i+j;r[j]=(1-v)*((1-u)*path[l][p]+u*path[l+1][p])+v*((1-u)*path[z][p]+u*path[z+1][p]);}return r;}
 static void build()throws Exception{
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r34/NagiBoneAutoV1.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var core=CubismMoc.instantiate(Files.readAllBytes(new File(dir,"../v1-turn-r34/viewer/Nagi.moc3").toPath())).instantiateModel();
 var frame=core.findParameterView("ParamBoneFrame");
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=0;i<97;i++){
 var row=rows.get(i+1).split(",");
 art[i]=ImageIO.read(new File(dir,"../v1-turn-r13/hair-art/"+row[2]+"-plain.png")).getRGB(0,0,W,H,null,0,W);
 live[i]=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 ha[i]=new boolean[W*H];hb[i]=new boolean[W*H];
 for(int j=0;j<W*H;j++){ha[i][j]=hair(art[i][j]);hb[i][j]=hair(live[i][j]);}}
 try(var log=new PrintWriter(new File(dir,"refine.csv"))){
 log.println("mesh,center,x,y,width,height,span,order,pixels,anchors");
 int job=0;
 for(int[] p:jobs){
 int t=p[0],x=p[1],y=p[2],w=p[3],h=p[4],order=p[5],span=p[6];
 String name="Hair_Refine"+t+"_"+(++job);
 int nx=(w+23)/24,ny=(h+23)/24;
 nodes.clear();
 for(int i=t-span;i<=t+span;i++){
 int n=i==t-span?t:i==t?t-span:i;frame.setValue(398+n);core.update();int j=0;
 for(var d:core.getDrawableViews()){
 String id=d.getId();if(!id.startsWith("Hair_")||id.contains("V14")||!(t==64?id.matches("Hair_(Back|SideBack).*"):t==17||job==7?id.contains("Bang"):job==8?id.matches("Hair_(Short|Temple).*"):id.contains("Long")&&!id.contains("Bang")))continue;
 var q=d.getVertexPositions();for(int l=0;l<q.length;l+=2){
 if(i==t-span)nodes.add(new Node(X(q[l]),Y(q[l+1]),new double[97],new double[97]));
 var v=nodes.get(j++);v.dx[n]=X(q[l])-v.x;v.dy[n]=Y(q[l+1])-v.y;
 }}}
 double[][] path=new double[(nx+1)*(ny+1)][];
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 var v=field(x+w*a/(double)nx,y+h*b/(double)ny,50);
 for(int l=0;l<v.length;l++)v[l]=12*tanh(v[l]/12);
 path[b*(nx+1)+a]=v;}
 var mask=ImageIO.read(new File(dir,"guards/"+name+".png"));if(mask.getWidth()!=w||mask.getHeight()!=h)throw new AssertionError(name);
 var img=new BufferedImage(w,h,2);int pixels=0;
 for(int u=2;u<w-2;u++)for(int v=2;v<h-2;v++){
 int j=(y+v)*W+x+u,c=art[t][j];boolean hl=ha[t][j],bl=hb[t][j];
 double a=min(1,min(min(u-2,w-u-3),min(v-2,h-v-3))/9.);
 if(t==50){
 if(y+v>=923||(live[t][j]>>>24)>248)continue;
 // Restore the opaque shirt behind the long strands only inside its silhouette.
 if((c>>8&255)>234||skin(c))continue;
 if(!enclosed(live[t],j)&&!near(hb[t],j,12))continue;
 a=1;
 {
 int shirt=0xffdbd5e5;
 for(int dist=1;dist<=48;dist++){
 int sample=art[t][j+(job==10?dist:-dist)];
 if((sample>>16&255)>172&&(sample>>8&255)<232&&(sample&255)>(sample>>16&255)){shirt=sample;break;}}
 c=shirt;}
 }else if(t==64){
 if(!hl||skin(live[t][j]))continue;
 if(job>2&&(!near(hb[t],j,11)||bl))continue;
 if(job<=2&&bl)a*=.55;
 }else if(t==17){
 if(!hl||!near(hb[t],j,26))continue;
 if(bl)a*=.60;
 }else{
 if(!hl&&!(flags(ha[t],j)!=0&&bl&&!skin(c)&&(c>>16&255)<185))continue;
 if(hl&&bl)a*=.55;
 if(!near(hb[t],j,9))continue;
 }
 if(t!=50)for(int i=t-span+1;i<t+span;i++){
 double f=strength(i,t,span);
 var s=interp(path,nx,ny,(u+.5)/w,(v+.5)/h,i);
 int l=j+(int)round(s[0])+W*(int)round(s[1]);
 if(l<11*W||l>=W*(H-11))continue;
 if((skin(art[i][l])&&skin(live[i][l]))||(flags(ha[i],l)!=0&&flags(hb[i],l)!=0))a=min(a,.025/f);
 if(!ha[i][l]&&!hb[i][l]&&hl&&t!=50&&i!=t)a=min(a,.48/f);
 }
 if(t!=50&&(mask.getRGB(u,v)&255)>0)continue;
 if(t==64&&job>2&&a<.65)continue;
 if(t==17&&!bl&&a<.55)continue;
 int alpha=(int)round(255*a);if(alpha<=0)continue;
 img.setRGB(u,v,alpha<<24|(c&0xffffff));pixels++;}
 log.println(name+","+t+","+x+","+y+","+w+","+h+","+span+","+order+","+pixels+","+nodes.size());log.flush();
 if(pixels==0||nodes.isEmpty())throw new AssertionError(name);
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
 for(int i=0;i<97;i++){
 float[] shape=xy.clone();
 for(int l=0;l<path.length;l++){shape[l*2]+=path[l][i*2]/.75;shape[l*2+1]+=path[l][i*2+1]/.75;}
 var f=new CArtMeshForm(d,order,(float)(strength(i,t,span)*(t==50?1:t==35?.87:.93)),shape,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 bind(m,d.getKeyformGridSource(),guid,ids);m.getRootPart().addChild(d,-1);
 }}
 art=null;live=null;ha=null;hb=null;core=null;m.setup();if(!m.saveModel(new File(dir,"NagiBoneAutoV1.cmo3"),false))throw new IOException();
 }
 static boolean near(boolean[] a,int j,int r){for(int d=0;d<=r;d++)if(a[j-d]||a[j+d]||a[j-d*W]||a[j+d*W])return true;return false;}
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
