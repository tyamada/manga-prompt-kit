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
class Rebuild60 {
 static File dir,old;
 static CModelSource m;
 static double[][] tip=new double[2][193];
 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+90)/.75);}
 static double ramp(double z){z=min(1,max(0,z));return z*z*(3-2*z);}
 static void add(String name,BufferedImage img,int x,int y,int side,int order)throws Exception{
 int w=img.getWidth(),h=img.getHeight(),nx=2,ny=8;
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var d=new CArtMeshSource(m);d.setId(new CDrawableId(name));d.setLocalName(name);d.setCulling(false);
 float[] xy=new float[(nx+1)*(ny+1)*2],uv=xy.clone();int[] tri=new int[nx*ny*6];int z=0;
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 int ix=b*(nx+1)+a,j=ix*2;uv[j]=a/(float)nx;uv[j+1]=b/(float)ny;
 xy[j]=cx(x+w*uv[j]);xy[j+1]=cy(y+h*uv[j+1]);
 if(a<nx&&b<ny)for(int corner:new int[]{0,1,nx+2,0,nx+2,nx+1})tri[z++]=ix+corner;}
 var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),tri,CoordType.Companion.c());
 d.setPositions(xy.clone());d.setIndices(tri);d.setUvs(uv.clone());var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
 edit.setEditableMesh(ed);d.addExtension(edit,-1);
 var image=CModelImage.Companion.a(m,name,new CImageResource(img,false),name,new CModelImageGuid(UUID.randomUUID()));
 var ext=new CTextureInputExtension(d);d.addExtension(ext,-1);var input=new CTextureInput_ModelImage(ext,image);
 var mat=new CAffine();mat.translate(cx(x),cy(y));mat.scale(1/.75,1/.75);input.setOptionalTransformOnCanvas(mat);
 ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 var ids=new ArrayList<CFormGuid>();float[] keys=new float[195];
 for(int f=-1;f<=193;f++){
 keys[f+1]=398+f*.5f;
 float[] points=xy.clone();
 if(order==1&&f>=0&&f<=192){
 // Extend opaque top guard over the full texture at the two rest keys.
 double q=ramp(min(f,192-f)/6.);
 for(int i=0;i<points.length;i+=2)points[i+1]=cy((y+h*uv[i+1])*(1+.5*(1-q))-505*(1-q));
 }
 if(side>=0&&f>=0&&f<=192)for(int i=0;i<points.length;i+=2){
 double dx=tip[side][f]-tip[side][0];double scale=.55+.42*uv[i+1];
 if(side==0&&dx<0||side==1&&dx>0)scale*=.52;
 points[i]+=max(-66,min(66,dx))*scale/.75;
 }
 var form=new CArtMeshForm(d,order,order==1||f<0||f>192?0f:1f,points,CoordType.Companion.c());
 form.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(form);form.setup(m,d);ids.add(form.getGuid());}
 var grid=d.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
 if(order==1)occlusion=d.getGuid();
 else {d.getClipGuidList().add(occlusion);d.setInvertClippingMask(true);}
 m.getRootPart().addChild(d,-1);
 }
 static com.live2d.type.CDrawableGuid occlusion;
 static void bodyMask()throws Exception{
 // Inverted clipping keeps the character's seams and exterior free of pigment.
 var mask=new BufferedImage(780,1344,2);
 boolean[] protect=new boolean[512*1024];
 for(int k=398;k<=494;k++){
 var img=ImageIO.read(new File(old,"edit"+k+".png"));
 for(int y=25;y<490;y++)for(int x=118;x<395;x++){
 int alpha=img.getRGB(x,y)>>>24;
 if(alpha<253)protect[x+y*512]=true;
 }}
 for(int y=0;y<1344;y++)for(int x=0;x<780;x++){
 int u=(x+378)/3,v=(y+90)/3;
 boolean hide=y<165||y>306||abs(x-390)>117;
 for(int i=-3;i<=3&&!hide;i++)for(int j=-3;j<=3;j++)if(protect[u+i+512*(v+j)]){hide=true;break;}
 if(hide)mask.setRGB(x,y,0xffffffff);
 }
 add("Inner60_BodyMask",mask,0,0,-1,1);
 }
 static void back()throws Exception{
 var ref=ImageIO.read(new File(old,"back46.png"));
 int w=704,h=1220;
 var dst=new BufferedImage(w,h,2);
 // Exclude every pixel near the external silhouette at any turn angle.
 boolean[] ok=new boolean[512*1024];Arrays.fill(ok,true);
 for(int k=398;k<=494;k++){
 var frame=ImageIO.read(new File(old,"edit"+k+".png"));
 for(int y=40;y<455;y++)for(int x=110;x<405;x++)if((frame.getRGB(x,y)>>>24)<128)ok[y*512+x]=false;
 }
 for(int y=70;y<1248;y++)for(int x=48;x<730;x++){
 int u=(x+378)/3,v=(y+90)/3;boolean inside=true;
 for(int i=-3;i<=3;i++)for(int j=-3;j<=3;j++)inside&=ok[u+i+512*(v+j)];
 if(!inside&&abs(x-390)>min(293,125+.16*y))continue;
 if(y<240&&pow((x-390)/177.,2)+pow((y-240)/167.,2)>1)continue;
 int c=ref.getRGB(x,y);
 double r=186+55*ramp((y-350)/300.)+44*ramp((y-550)/370.);
 double a=ramp((r-abs(x-390))/12.)*ramp((y-70)/30.)*ramp((1240-y-24*cos(.056*x))/30.);
 if((c>>>24)<220&&a>.01){
 int q=ref.getRGB(390+(int)((x-390)*.61),min(1160,max(125,y)));
 c=(q>>>24)>225?q:0xff403f5a;
 }
 int alpha=(int)round(max(a*255,(c>>>24)*ramp((y-70)/15.)*ramp((1247-y)/8.)*ramp((r+26-abs(x-390))/16.)));
 if(alpha>0)dst.setRGB(x-40,y-50,alpha<<24|c&0xffffff);
 }
 add("Inner60_Back",dst,40,50,-1,2);
 }
 static void bangs(int side)throws Exception{
 var dst=new BufferedImage(180,284,2);
 var g=dst.createGraphics();g.setRenderingHint(java.awt.RenderingHints.KEY_ANTIALIASING,java.awt.RenderingHints.VALUE_ANTIALIAS_ON);
 if(side==1){g.translate(180,0);g.scale(-1,1);}
 var path=new java.awt.geom.Path2D.Double();
 path.moveTo(116,11);path.curveTo(47,22,24,92,32,155);path.curveTo(35,194,49,235,79,264);
 path.curveTo(62,221,59,192,66,156);path.curveTo(65,183,75,207,85,218);
 path.curveTo(78,153,100,105,122,69);path.curveTo(141,31,139,12,116,11);path.closePath();
 g.setPaint(new java.awt.GradientPaint(30,60,new java.awt.Color(0x33334d),94,64,new java.awt.Color(0x484666)));
 g.fill(path);g.setStroke(new java.awt.BasicStroke(1.45f));g.setColor(new java.awt.Color(0x252639));g.draw(path);
 g.clip(path);g.setColor(new java.awt.Color(0x565275));g.draw(new java.awt.geom.CubicCurve2D.Double(91,28,30,100,40,189,74,256));
 g.setColor(new java.awt.Color(0x2e2f48));g.draw(new java.awt.geom.CubicCurve2D.Double(99,39,75,68,47,129,65,213));g.dispose();
 add("Inner60_Bang_"+(side==0?"R":"L"),dst,side==0?211:400,102,side,3);
 }
 static void build()throws Exception{
 for(String row:Files.readAllLines(new File(dir,"../v1-turn-r59/tracks59.csv").toPath())){
 var a=row.split(",");if(a[0].startsWith("Hair_BangTemple_"))tip[a[0].endsWith("_R")?0:1][Integer.parseInt(a[1])]=Double.parseDouble(a[6]);
 }
 m=CModelSource.Companion.a(new File(dir,"../v1-turn-r59/NagiV1R59.cmo3"),false);
 bodyMask();back();bangs(0);bangs(1);
 try(var log=new PrintWriter(new File(dir,"changes.csv"))){
 log.println("id,keysChanged");
 for(var a:m.getAllArtMeshes()){
 String id=a.getId().toString();
 boolean patch=id.startsWith("Detail51_R54_");
 boolean shortEdge=id.matches("Under_Edge_Hair_(Short|Temple).*");
 boolean longEdge=id.matches("Under_Edge_Hair_Long(Root|Side).*");
 if(!(patch||shortEdge||longEdge))continue;
 var bind=a.getKeyformGridSource().getKeyformBindings();
 if(bind.size()!=1||!bind.get(0).getParameterId().toString().equals("ParamBoneFrame"))throw new IOException(id+" "+bind);
 var keys=bind.get(0).getKeys();int n=0;
 if(keys.size()!=a.getKeyforms().size())throw new IOException(id);
 for(int i=0;i<keys.size();i++){
 float f=keys.get(i);if(f<=398||f>=494)continue;
 var form=a.getKeyforms().get(i);double alpha=form.getOpacity();
 if(alpha<=0)continue;
 double gain=patch?0:shortEdge?.11:id.contains("LongRoot")?.025:(.13+.87*(1-ramp((f-404)/7.)));
 form.setOpacity((float)(alpha*gain));n++;
 }
 if(n>0)log.println(id+","+n);
 }}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R60.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{dir=new File(args[0]);old=new File(System.getProperty("prior"));build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
