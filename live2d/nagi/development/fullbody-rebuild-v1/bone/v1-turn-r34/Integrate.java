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

public class Integrate {
 static File dir;
 static final double S=3718./930;
 static double X(double u){return 320+2048*u/S;}
 static double Y(double v){return 981+(-2048*v+2048-3900)/S;}
 static float cx(double x){return (float)(1024+(x-320)*S);}
 static float cy(double y){return (float)(3900+(y-981)*S);}
 static String[] parts={"Back","Long","Short","Bangs"};
 static int[] order={431,531,557,561};
 static int group(String s){return s.matches("Hair_(Back|SideBack).*")?0:s.contains("Long")&&!s.contains("Bang")?1:s.matches("Hair_(Short|Temple).*")?2:3;}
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
 static BufferedImage[] refs=new BufferedImage[97],prior=new BufferedImage[97];
 static void screen(BufferedImage im,int x,int y,double[][] path,int k)throws Exception{
 int w=im.getWidth(),h=im.getHeight();
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=1;i<96;i++){
 var row=rows.get(i+1).split(",");
 if(!row[3].equals("0")||refs[i]!=null)continue;
 refs[i]=ImageIO.read(new File(dir,"../v1-turn-r13/hair-art/"+row[2]+"-plain.png"));
 prior[i]=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png"));
 }
 for(int a=0;a<w;a++)for(int b=0;b<h;b++){
 int c=im.getRGB(a,b);if((c>>>24)==0)continue;
 double u=(a+.5)*4/w,v=(b+.5)*10/h;int l=(int)v*5+(int)u;u-=floor(u);v-=floor(v);
 double good=0,bad=0,empty=0;
 for(int i=1;i<96;i++)if(refs[i]!=null){
 double[] q={x+a+.5,y+b+.5};
 for(int z=0;z<2;z++){
 int t=2*i+z;
 q[z]+=(1-v)*((1-u)*path[l][t]+u*path[l+1][t])+v*((1-u)*path[l+5][t]+u*path[l+6][t]);}
 int px=(int)(390+(q[0]-320)*S*.75),py=(int)(cy(q[1])*.75-137);
 if(px<0||px>=780||py<0||py>=933)continue;
 int art=refs[i].getRGB(px,py),old=prior[i].getRGB(px,py);
 if(Audit.hair(art)){good++;if((old>>>24)<160)empty++;}
 else if(!Audit.hair(old))bad+=Audit.skin(art)?3:1.4;
 else bad+=.35;
 }
 double gain=min(1,max(0,(good-1.9*bad-5)/18));
 if(empty>1&&good>bad)gain=1;
 if(!Audit.hair(c))gain=0;
 im.setRGB(a,b,(int)round((c>>>24)*gain)<<24|(c&0xffffff));
 }
 }
 static void build()throws Exception{
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r33/NagiBoneAutoV1.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var core=CubismMoc.instantiate(Files.readAllBytes(new File(dir,"../v1-turn-r33/viewer/Nagi.moc3").toPath())).instantiateModel();
 var frame=core.findParameterView("ParamBoneFrame");
 try(var log=new PrintWriter(new File(dir,"integration.csv"))){
 log.println("mesh,frame,sourceVertices,pivotX,pivotY,degrees,opacity");
 for(int k=0;k<4;k++)for(int side=0;side<2;side++){
 String name="Hair_V14_"+parts[k]+(side==0?"_R":"_L");
 var src=ImageIO.read(new File(dir,"../../artwork/N0278/hair-8views-v14/layers/"+new String[]{"back","side","side","bangs"}[k]+"/front.png"));
 int x=640,y=1024,r=0,bottom=0;
 for(int u=0;u<640;u++)for(int v=0;v<1024;v++){
 int col=src.getRGB(u,v);
 if((u<320?0:1)!=side||k==1&&v<177||k==2&&v>=177||(col>>>24)<12){src.setRGB(u,v,0);continue;}
 x=min(x,u);y=min(y,v);r=max(r,u+1);bottom=max(bottom,v+1);}
 x-=3;y-=3;int w=r-x+3,h=bottom-y+3;
 var img=new BufferedImage(w,h,2);img.setRGB(0,0,w,h,src.getRGB(x,y,w,h,null,0,w),0,w);
 nodes.clear();
 for(int i=0;i<97;i++){
 frame.setValue(398+i);core.update();int j=0;
 for(var d:core.getDrawableViews()){
 String id=d.getId();if(!id.startsWith("Hair_")||group(id)!=k||id.endsWith(side==0?"_L":"_R"))continue;
 var p=d.getVertexPositions();
 for(int l=0;l<p.length;l+=2){
 if(i==0)nodes.add(new Node(X(p[l]),Y(p[l+1]),new double[97],new double[97]));
 var q=nodes.get(j++);q.dx[i]=X(p[l])-q.x;q.dy[i]=Y(p[l+1])-q.y;
 }}}
 var rot=new CRotationDeformerSource(m);rot.setId(new CDeformerId("V14_Pivot_"+name));rot.setLocalName(rot.getId().toString());
 rot.setCircleRadiusOnCanvas(13);rot.setHandleLengthOnCanvas(28);
 var warp=new CWarpDeformerSource(m);warp.setId(new CDeformerId("V14_Bend_"+name));warp.setLocalName(warp.getId().toString());warp.setTargetDeformerGuid(rot.getGuid());
 warp.setRow(10);warp.setCol(4);
 var ri=new ArrayList<CFormGuid>();var wi=new ArrayList<CFormGuid>();
 double[][] path=new double[55][];double sigma=new double[]{19,12,10,14}[k];
 for(int l=0;l<55;l++)path[l]=field(x+w*(l%5)/4.,y+h*(l/5)/10.,sigma);
 screen(img,x,y,path,k);
 var maskFile=new File(dir,"guards/"+name+".png");
 if(maskFile.isFile()){
 var mask=ImageIO.read(maskFile);if(mask.getWidth()!=w||mask.getHeight()!=h)throw new AssertionError(name);
 for(int a=0;a<w;a++)for(int j=0;j<h;j++)if((mask.getRGB(a,j)&255)>0)img.setRGB(a,j,0);
 }float[] opacity=new float[97];
 for(int i=0;i<97;i++){
 double dx=path[2][2*i],dy=path[2][2*i+1];
 double angle=-atan2(path[52][2*i]-dx,h+path[52][2*i+1]-dy);
 var rotf=new CRotationDeformerForm();rotf.setScale(1);rotf.setOriginX(cx(x+w*.5+dx));rotf.setOriginY(cy(y+dy));rotf.setAngle((float)toDegrees(angle));
 rotf.setGuid(new CFormGuid(UUID.randomUUID()));rot.getKeyforms().add(rotf);rotf.setup(m,rot);ri.add(rotf.getGuid());
 var wf=new CWarpDeformerForm();float[] pts=new float[110];
 for(int l=0;l<55;l++){
 double a=w*((l%5)/4.-.5)+path[l][2*i]-dx,z=h*(l/5)/10.+path[l][2*i+1]-dy;
 pts[2*l]=(float)(S*(a*cos(angle)+z*sin(angle)));pts[2*l+1]=(float)(S*(z*cos(angle)-a*sin(angle)));}
 wf.setPositions(pts);wf.setGuid(new CFormGuid(UUID.randomUUID()));warp.getKeyforms().add(wf);wf.setup(m,warp);wi.add(wf.getGuid());
 double f=min(1,min(i,96-i)/8.);
 opacity[i]=(float)(new double[]{.45,.39,.23,.23}[k]*f*f*(3-2*f));
 log.println(name+","+i+","+nodes.size()+","+dx+","+dy+","+toDegrees(angle)+","+opacity[i]);
 }
 bind(m,rot.getKeyformGridSource(),guid,ri);m.getRootPart().addChild(rot,-1);
 bind(m,warp.getKeyformGridSource(),guid,wi);m.getRootPart().addChild(warp,-1);m.setup();
 var model=m.createModelInstance(RenderType.NORMAL);var def=model.getDeformer(warp.getId());
 int nx=12,ny=30;
  var d=new CArtMeshSource(m);d.setId(new CDrawableId(name));d.setLocalName(name);d.setCulling(false);
 d.setTargetDeformerGuid(warp.getGuid());
 float[] xy=new float[(nx+1)*(ny+1)*2],uv=xy.clone(),pos=xy.clone();int[] tri=new int[nx*ny*6];int z=0;
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 int ix=b*(nx+1)+a,j=ix*2;uv[j]=a/(float)nx;uv[j+1]=b/(float)ny;
 xy[j]=pos[j]=cx(x+w*uv[j]);xy[j+1]=pos[j+1]=cy(y+h*uv[j+1]);
 {var p=def.transformCanvasToLocal(new GVector2(xy[j],xy[j+1]),new GVector2(),0);pos[j]=p.getX();pos[j+1]=p.getY();}
 if(a<nx&&b<ny)for(int t:new int[]{0,1,nx+2,0,nx+2,nx+1})tri[z++]=ix+t;}
 var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),tri,CoordType.Companion.c());
 d.setPositions(xy.clone());d.setIndices(tri);d.setUvs(uv.clone());var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
 edit.setEditableMesh(ed);d.addExtension(edit,-1);
 var image=CModelImage.Companion.a(m,name,new CImageResource(img,false),name,new CModelImageGuid(UUID.randomUUID()));
 var ext=new CTextureInputExtension(d);d.addExtension(ext,-1);var input=new CTextureInput_ModelImage(ext,image);
 var mat=new CAffine();mat.translate(cx(x),cy(y));mat.scale(S,S);input.setOptionalTransformOnCanvas(mat);
 ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();

 var ids=new ArrayList<CFormGuid>();
 for(int i=0;i<97;i++){
 var f=new CArtMeshForm(d,order[k],opacity[i],pos.clone(),CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 bind(m,d.getKeyformGridSource(),guid,ids);m.getRootPart().addChild(d,-1);
 model.dispose();m.setup();System.out.println(name+" "+x+","+y+" "+w+"x"+h);
 }}
 if(!m.saveModel(new File(dir,"NagiBoneAutoV1.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
