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
 static int[][] jobs={{63,514,300,116,270,621,6},{18,422,236,110,190,622,5},{66,383,135,155,174,623,5},{81,188,494,140,439,624,5}};
 static String[] groups={"back","short","bangs","long"};
 static String[] match={"(Back|SideBack)","(Short|Temple)","Bang","Long"};
 static void attach(CModelSource m)throws Exception{
  try(var log=new PrintWriter(new File(dir,"bones.csv"))){
   log.println("axis,frame,dx,angleDelta");
   for(var mesh:m.getAllArtMeshes())if(mesh.getId().toString().startsWith("Hair_Refine50_")){
    float[] alpha=mesh.getId().toString().endsWith("_10")?new float[]{.88f,.66f,.42f,.24f,.11f,.03f}:new float[]{.93f,.78f,.60f,.48f,.34f,.16f};
    for(int i=0;i<alpha.length;i++)mesh.getKeyforms().get(51+i).setOpacity(alpha[i]);
   }
   for(int k=0;k<4;k++)for(var mesh:m.getAllArtMeshes()){
    String id=mesh.getId().toString();
    if(!id.matches("Hair_"+match[k]+".*"+(k==3?"_R":k==2?"(_C|_L)":"_L")))continue;
    var parent=m.getDeformerSource(mesh.getTargetDeformerGuid());
    if(parent instanceof CWarpDeformerSource warp){
     for(int i=1;i<96;i++){
      double amp=strength(i,jobs[k][0],jobs[k][6])*(k==2?-.28:-.65);
      if(amp==0)continue;
      var form=warp.getKeyforms().get(i);float[] xy=form.getPositions().clone();

      form.setPositions(xy);
      var tip=m.getAllArtMeshes().stream().filter(a->a.getId().toString().equals("Tip_"+id)).findFirst().get();
      var tw=(CWarpDeformerSource)m.getDeformerSource(tip.getTargetDeformerGuid());
      var tf=tw.getKeyforms().get(i);float[] q=tf.getPositions().clone();
      for(int j=q.length-10;j<q.length;j+=2)q[j]+=amp*.5;
      tf.setPositions(q);
     }
     parent=m.getDeformerSource(warp.getTargetDeformerGuid());
    }
    var pivot=(CRotationDeformerSource)parent;
    if(pivot.getKeyforms().size()!=524)throw new Error(id);
    for(int i=1;i<96;i++){
     double w=strength(i,jobs[k][0],jobs[k][6]+2);
     if(w==0)continue;
     var f=pivot.getKeyforms().get(355+i);
     double dx=w*new double[]{0,.8,0,-5.8}[k],angle=w*new double[]{0,-.08,0,.11}[k];
     f.setOriginX((float)(f.getOriginX()+dx/.75));f.setAngle((float)(f.getAngle()+angle));
     log.println(pivot.getId()+","+i+","+dx+","+angle);
    }
   }
  }
  m.setup();
 } static double strength(int i,int t,int span){
 double u=abs(i-t)/(double)(t==63&&i>t?2:span);return u>=1?0:.5+.5*cos(PI*u);}
 static double[] interp(double[][] path,int nx,int ny,double a,double b,int i){
 double u=min(nx-.00001,a*nx),v=min(ny-.00001,b*ny);int l=(int)v*(nx+1)+(int)u;u-=floor(u);v-=floor(v);int z=l+nx+1;double[] r=new double[2];
 for(int j=0;j<2;j++){int p=2*i+j;r[j]=(1-v)*((1-u)*path[l][p]+u*path[l+1][p])+v*((1-u)*path[z][p]+u*path[z+1][p]);}return r;}
 static void build()throws Exception{
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r42/NagiBoneAutoV1.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var core=CubismMoc.instantiate(Files.readAllBytes(new File(dir,"../v1-turn-r42/viewer/Nagi.moc3").toPath())).instantiateModel();
 var frame=core.findParameterView("ParamBoneFrame");
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=0;i<97;i++){
 var row=rows.get(i+1).split(",");
 art[i]=ImageIO.read(new File(dir,String.format("../../artwork/turn-hair-imagegen-v61/composite/f%03d.png",3*((i+1)/3)))).getRGB(0,0,W,H,null,0,W);
 live[i]=ImageIO.read(new File(System.getProperty("prior"),"ZoomHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 ha[i]=new boolean[W*H];hb[i]=new boolean[W*H];
 for(int j=0;j<W*H;j++){ha[i][j]=hair(art[i][j]);hb[i][j]=hair(live[i][j]);}}
 try(var log=new PrintWriter(new File(dir,"refine.csv"))){
 log.println("mesh,center,x,y,width,height,span,order,pixels,anchors");
 attach(m);
 var seams=Files.readAllLines(dir.toPath().resolve("seams.csv"));
 try(var log2=new PrintWriter(new File(dir,"bend.csv"))){
 log2.println("frame,part,peakLocalShift");
 for(int i=56;i<=69;i++){
  frame.setValue(398+i);core.update();
  for(var mesh:m.getAllArtMeshes()){
   String id=mesh.getId().toString();
   if(!id.matches("(Tip_)?Hair_(Back|SideBack).*_L"))continue;
   var hold=new HashSet<Integer>();
   for(String row:seams)if(row.startsWith(id.replace("Tip_","")+","))hold.add(Integer.valueOf(row.split(",")[id.startsWith("Tip_")?2:1]));
   var f=mesh.getKeyforms().get(355+i);var z=f.getPositions().clone();
   var q=core.findDrawableView(id).getVertexPositions();double peak=0;
   for(int j=0;j<z.length;j+=2){
    if(hold.contains(j/2))continue;
    double y=Y(q[j+1]),x=X(q[j]);
    double dx=6.8*strength(i,62,7)*min(1,max(0,(y-340)/95))*min(1,max(0,(775-y)/155))*min(1,max(0,(x-460)/80));
    z[j]+=dx;peak=max(peak,dx);
   }
   if(peak>0){f.setPositions(z);log2.println(i+","+id+","+peak);}
  }
 }}
 m.setup();int job=0;
 for(int[] p:jobs){
 int t=p[0],x=p[1],y=p[2],w=p[3],h=p[4],order=p[5],span=p[6];
 String name="Edge43_"+t+"_"+(++job);
 int nx=(w+23)/24,ny=(h+23)/24;
 nodes.clear();int[] layer=ImageIO.read(new File(dir,String.format("../../artwork/turn-hair-imagegen-v61/layers/%s/f%03d.png",groups[job-1],3*((t+1)/3)))).getRGB(0,0,W,H,null,0,W);
 for(int i=t-span;i<=t+span;i++){
 int n=i==t-span?t:i==t?t-span:i;frame.setValue(398+n);core.update();int j=0;
 for(var d:core.getDrawableViews()){
 String id=d.getId();
 if(!id.matches("(Tip_)?Hair_"+match[job-1]+".*"))continue;
 if(!id.endsWith(x>390?"_L":"_R"))continue;
 var q=d.getVertexPositions();for(int l=0;l<q.length;l+=2){
 if(i==t-span)nodes.add(new Node(X(q[l]),Y(q[l+1]),new double[97],new double[97]));
 var v=nodes.get(j++);v.dx[n]=X(q[l])-v.x;v.dy[n]=Y(q[l+1])-v.y;
 }}}
 double[][] path=new double[(nx+1)*(ny+1)][];
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 var v=field(x+w*a/(double)nx,y+h*b/(double)ny,50);
 for(int l=0;l<v.length;l++){
 v[l]=14*tanh(v[l]/14);} path[b*(nx+1)+a]=v;}
 var img=new BufferedImage(w,h,2);int pixels=0;
 for(int u=2;u<w-2;u++)for(int v=2;v<h-2;v++){if(y+v>=910)continue;
 int j=(y+v)*W+x+u,c=art[t][j];boolean hl=ha[t][j],bl=hb[t][j];
 double a=min(1,min(min(u-2,w-u-3),min(v-2,h-v-3))/9.);
 int xx=x+u,yy=y+v;
 if(job==3&&xx>=435&&xx<=530&&yy<254)continue; if(!hl||!hair(layer[j])||layer[j]!=c)continue;
 if(job==1&&xx<538||job==2&&xx<434&&yy<294||job==3&&yy>259&&xx>470||job==4&&xx<204)continue;
 if(job==2&&yy<304&&xx<453)continue;
 if(!bl&&!near(hb[t],j,job==4?20:job==1?12:9))continue;
 if(job==2&&!bl&&yy<280&&xx<460)continue;
 if(job==3&&!bl&&yy>264)continue;
 if(bl&&!nearLight(hb[t],j,11))continue; // Preserve visible light and skin openings shared with the artwork.
 for(int i=t-span+1;i<t+span;i++){
 double f=strength(i,t,span);if(f<.055)continue;
 var shift=interp(path,nx,ny,(u+.5)/w,(v+.5)/h,i);
 int l=j+(int)round(shift[0])+W*(int)round(shift[1]);
 if(l<12*W||l>=(H-12)*W){a=0;break;} if(job==1&&(live[i][l]>>>24)<250)a=0; if(!ha[i][l]&&!hb[i][l]&&(job!=4||f>.85))a=0;
 if(hl){
 for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int n=l+W*dy+dx;
 if((job!=4||f>.85)&&flags(ha[i],n)!=0&&flags(hb[i],n)!=0&&(skin(live[i][n])||(live[i][n]>>16&255)>145)&&hair(art[i][n])==false)a=0;
 }
 }
 if(job!=4&&i!=t&&f>.24&&hl!=ha[i][l]&&ha[i][l]==hb[i][l])a=min(a,.48/f);
 }
 if(a<.005)continue;
 int alpha=(int)round(255*a);if(alpha<=0)continue;
 img.setRGB(u,v,alpha<<24|(c&0xffffff));pixels++;}
 // Ease the opacity mask without blurring the artwork.
 int[] raw=img.getRGB(0,0,w,h,null,0,w);
 for(int yy=2;yy<h-2;yy++)for(int xx=2;xx<w-2;xx++){
 int j=yy*w+xx,c=raw[j];if((c>>>24)==0)continue;
 double mean=0;
 for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++)mean+=(3-abs(dx))*(3-abs(dy))*(raw[j+dy*w+dx]>>>24)/81.;
 int alpha=(int)round(.3*(c>>>24)+.7*mean);
 img.setRGB(xx,yy,alpha<<24|(c&0xffffff));}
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
 float opacity=(float)(strength(i,t,span)*(job==1?.82:job==4?.98:.90));

 var f=new CArtMeshForm(d,order,opacity,shape,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 bind(m,d.getKeyformGridSource(),guid,ids);m.getRootPart().addChild(d,-1);
 }}
 art=null;live=null;ha=null;hb=null;m.setup();if(!m.saveModel(new File(dir,"NagiBoneAutoV1.cmo3"),false))throw new IOException();
 }
 static boolean nearLight(boolean[] b,int j,int r){for(int d=1;d<=r;d++)if(!b[j-d]||!b[j+d])return true;return false;} static boolean near(boolean[] a,int j,int r){for(int d=0;d<=r;d++)if(a[j-d]||a[j+d]||a[j-d*W]||a[j+d*W])return true;return false;}
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
