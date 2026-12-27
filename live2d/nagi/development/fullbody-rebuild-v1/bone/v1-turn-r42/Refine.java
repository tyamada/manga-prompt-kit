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
 static void attach(CModelSource m,CParameterGuid guid)throws Exception{
 var seam=Files.readAllLines(dir.toPath().resolve("seams.csv"));
 try(var log=new PrintWriter(new File(dir,"warp.csv"))){
 log.println("mesh,parent,x,y,w,h,pinned,peak");
 for(var d:m.getAllArtMeshes()){
 String id=d.getId().toString();if(!id.matches("(Tip_)?Hair_(Short|Temple|Bang).*"))continue;
 boolean tip=id.startsWith("Tip_"),left=id.endsWith("_R"),bang=id.contains("Bang");
 String base=id.replace("Tip_","");
 var joins=new ArrayList<Integer>();
 for(var line:seam)if(line.startsWith(base+","))joins.add(Integer.parseInt(line.split(",")[tip?2:1]));
 double x=1e9,y=1e9,r=-1e9,b=-1e9;
 for(var f:d.getKeyforms()){
 var p=f.getPositions();
 for(int j=0;j<p.length;j+=2){x=min(x,p[j]);y=min(y,p[j+1]);r=max(r,p[j]);b=max(b,p[j+1]);}}
 x=floor(x)-2;y=floor(y)-2;double w=ceil(r)+2-x,h=ceil(b)+2-y;
 int nx=4,ny=12;boolean[] pin=new boolean[(ny+1)*(nx+1)];
 for(var f:d.getKeyforms()){
 var p=f.getPositions().clone();
 for(int j=0;j<p.length;j+=2){p[j]=(float)((p[j]-x)/w);p[j+1]=(float)((p[j+1]-y)/h);}
 for(int v:joins)for(int row=max(0,(int)(p[2*v+1]*ny)-1);row<=min(ny,(int)(p[2*v+1]*ny)+2);row++)
 for(int col=0;col<=nx;col++)pin[row*(nx+1)+col]=true;
 f.setPositions(p);}
 var warp=new CWarpDeformerSource(m);warp.setId(new CDeformerId("W42_"+id));warp.setLocalName("W42_"+id);
 warp.setTargetDeformerGuid(d.getTargetDeformerGuid());warp.setRow(ny);warp.setCol(nx);
 var ids=new ArrayList<CFormGuid>();double peak=0;
 for(int i=0;i<97;i++){
 var form=new CWarpDeformerForm();float[] a=new float[pin.length*2];
 double bend=bang?.22*(strength(i,35,4)-strength(i,72,7)):
 left?1.9*strength(i,72,7)+1.45*strength(i,66,4)+2.4*strength(i,94,2)-.55*strength(i,32,4):
 -1.9*strength(i,23,7)-1.35*strength(i,32,4)-.95*strength(i,35,3);
 double amp=min(1,min(w,h)/25.)*(tip?1:.35);
 for(int j=0;j<pin.length;j++){
 double u=(j%(nx+1))/(double)nx,v=(j/(nx+1))/(double)ny;
 double dx=pin[j]?0:amp*bend*(tip?v*v*(1.4-.4*v):sin(v*PI))*(1+.14*(u-.5));
 peak=max(peak,abs(dx));a[2*j]=(float)(x+w*u+dx);a[2*j+1]=(float)(y+h*v);}
 form.setPositions(a);form.setGuid(new CFormGuid(UUID.randomUUID()));warp.getKeyforms().add(form);form.setup(m,warp);ids.add(form.getGuid());}
 int count=0;for(boolean q:pin)if(q)count++;
 log.println(id+","+m.getDeformerSource(d.getTargetDeformerGuid()).getId()+","+x+","+y+","+w+","+h+","+count+","+peak);
 bind(m,warp.getKeyformGridSource(),guid,ids);m.getRootPart().addChild(warp,-1);d.setTargetDeformerGuid(warp.getGuid());
 }}m.setup();}

 static int[][] jobs={
 {23,391,296,92,113,610,6},{72,297,294,119,118,611,6},
 {32,404,249,86,153,612,3},{35,438,251,93,142,613,3},
 {66,288,275,114,134,614,3},{94,243,247,112,149,615,2},
 {32,207,270,101,119,616,3}};
 static double[][][] root=new double[2][97][2];
 static void readRoot()throws Exception{
 for(String line:Files.readAllLines(new File(dir,"../v1-turn-r38/bones.csv").toPath())){
 if(!line.startsWith("Hair_ShortRoot_"))continue;
 var r=line.split(",");int i=Integer.parseInt(r[1])-398;if(i<0||i>=97)continue;
 for(int j=0;j<2;j++)root[r[0].endsWith("_R")?0:1][i][j]=-16.5*Double.parseDouble(r[8+j]);}}
 static double strength(int i,int t,int span){
 double u=abs(i-t)/(double)span;return u>=1?0:.5+.5*cos(PI*u);}
 static double[] interp(double[][] path,int nx,int ny,double a,double b,int i){
 double u=min(nx-.00001,a*nx),v=min(ny-.00001,b*ny);int l=(int)v*(nx+1)+(int)u;u-=floor(u);v-=floor(v);int z=l+nx+1;double[] r=new double[2];
 for(int j=0;j<2;j++){int p=2*i+j;r[j]=(1-v)*((1-u)*path[l][p]+u*path[l+1][p])+v*((1-u)*path[z][p]+u*path[z+1][p]);}return r;}
 static void build()throws Exception{
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r41/NagiBoneAutoV1.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var core=CubismMoc.instantiate(Files.readAllBytes(new File(dir,"../v1-turn-r41/viewer/Nagi.moc3").toPath())).instantiateModel();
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
 attach(m,guid);readRoot();int job=0;
 for(int[] p:jobs){
 int t=p[0],x=p[1],y=p[2],w=p[3],h=p[4],order=p[5],span=p[6];
 String name="Edge42_"+t+"_"+(++job);
 int nx=(w+23)/24,ny=(h+23)/24;
 nodes.clear();
 for(int i=t-span;i<=t+span;i++){
 int n=i==t-span?t:i==t?t-span:i;frame.setValue(398+n);core.update();int j=0;
 for(var d:core.getDrawableViews()){
 String id=d.getId();
 if(!id.matches("(Tip_)?Hair_(Short|Temple|Bang).*"))continue;
 if(!id.endsWith(x>390?"_L":"_R"))continue;
 var q=d.getVertexPositions();for(int l=0;l<q.length;l+=2){
 if(i==t-span)nodes.add(new Node(X(q[l]),Y(q[l+1]),new double[97],new double[97]));
 var v=nodes.get(j++);v.dx[n]=X(q[l])-v.x;v.dy[n]=Y(q[l+1])-v.y;
 }}}
 double[][] path=new double[(nx+1)*(ny+1)][];
 for(int b=0;b<=ny;b++)for(int a=0;a<=nx;a++){
 var v=field(x+w*a/(double)nx,y+h*b/(double)ny,50);
 for(int l=0;l<v.length;l++){
 int side=x<340?0:1;
 double wt=job<=6||job==10?.20:.14*(1-b/(double)ny);
 double dx=root[side][l/2][l%2]-root[side][t][l%2];
 v[l]=7*tanh(((1-wt)*v[l]+wt*dx)/7);
 }
 path[b*(nx+1)+a]=v;}
 var img=new BufferedImage(w,h,2);int pixels=0;
 for(int u=2;u<w-2;u++)for(int v=2;v<h-2;v++){
 int j=(y+v)*W+x+u,c=art[t][j];boolean hl=ha[t][j],bl=hb[t][j];
 double a=min(1,min(min(u-2,w-u-3),min(v-2,h-v-3))/9.);
 int xx=x+u,yy=y+v;
 if((live[t][j]>>>24)<245)continue;

 double edge=min(min(u-2,w-u-3),min(v-2,h-v-3));
 a=min(1,edge/14.);
 if(!hl&&!bl&&!near(hb[t],j,4))continue;
 if(yy>=312&&yy<392&&((t==23&&xx<450)||(t==72&&xx>343)||(t==66&&xx>335)||(t==94&&xx>287)||(t==32&&x>390&&xx<462)||(t==35&&xx<492))&&skin(c))a=min(1,edge/6.);
 if(!hl&&!skin(c))continue;
 if(!bl&&!skin(live[t][j])&&!near(hb[t],j,3))continue;
 if(t==32&&x<390&&xx>247&&yy<313)continue;
 if(t==32&&x>390&&xx>476)a*=max(0,(485-xx)/9.);
 if(t==35&&xx>517)a*=max(0,(526-xx)/9.);
 if(t==66&&xx<306)a*=max(0,(xx-298)/8.);
 if(t==94&&xx<270)a*=max(0,(xx-259)/11.);
 if(t==23&&xx>464)a*=max(0,(477-xx)/13.);
 if(yy<310&&((x>390&&xx<(t==35?495:448))||(x<390&&xx>(t==94?305:t==32?253:342))))continue;
 if(yy<310&&xx>305&&xx<445)continue;
 if(t==94)a*=min(1,max(0,(xx-241)/22.));
 if(t==32&&x<390)a*=min(1,max(0,(xx-222)/16.));
 if(t==66)a*=min(1,max(0,(xx-282)/20.));
  if(a<.005)continue;
 // Preserve visible light and skin openings shared with the artwork.
 for(int i=t-span+1;i<t+span;i++){
 double f=strength(i,t,span);if(f<.055)continue;
 var shift=interp(path,nx,ny,(u+.5)/w,(v+.5)/h,i);
 int l=j+(int)round(shift[0])+W*(int)round(shift[1]);
 if((live[i][l]>>>24)<246)a=0;
 if(hl){
 for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int n=l+W*dy+dx;
 if(flags(ha[i],n)!=0&&flags(hb[i],n)!=0&&(skin(live[i][n])||(live[i][n]>>16&255)>145)&&hair(art[i][n])==false)a=0;
 }
 }
 if(i!=t&&f>.24&&hl!=ha[i][l]&&ha[i][l]==hb[i][l])a=min(a,.48/f);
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
 float opacity=(float)(strength(i,t,span)*(t==94?.83:.97));
 if(t==15&&i==14)opacity=.969f;
 var f=new CArtMeshForm(d,order,opacity,shape,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 bind(m,d.getKeyformGridSource(),guid,ids);m.getRootPart().addChild(d,-1);
 }}
 art=null;live=null;ha=null;hb=null;m.setup();if(!m.saveModel(new File(dir,"NagiBoneAutoV1.cmo3"),false))throw new IOException();
 }
 static boolean near(boolean[] a,int j,int r){for(int d=0;d<=r;d++)if(a[j-d]||a[j+d]||a[j-d*W]||a[j+d*W])return true;return false;}
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
