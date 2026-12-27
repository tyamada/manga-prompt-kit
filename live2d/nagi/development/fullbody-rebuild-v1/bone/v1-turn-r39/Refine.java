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
 {15,311,111,159,130,585,4},{17,338,111,146,128,586,3},{20,325,111,152,134,587,4},
 {15,248,139,99,117,585,4},{17,218,139,105,120,586,3},{20,210,139,107,122,587,4},
 {23,410,139,174,255,588,8},{72,165,138,182,254,588,8},
 {78,218,206,132,196,589,4},{23,210,145,94,111,588,5}};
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
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r38/NagiBoneAutoV1.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var core=CubismMoc.instantiate(Files.readAllBytes(new File(dir,"../v1-turn-r38/viewer/Nagi.moc3").toPath())).instantiateModel();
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
 readRoot();int job=0;
 for(int[] p:jobs){
 int t=p[0],x=p[1],y=p[2],w=p[3],h=p[4],order=p[5],span=p[6];
 String name="Lock39_"+t+"_"+(++job);
 int nx=(w+23)/24,ny=(h+23)/24;
 nodes.clear();
 for(int i=t-span;i<=t+span;i++){
 int n=i==t-span?t:i==t?t-span:i;frame.setValue(398+n);core.update();int j=0;
 for(var d:core.getDrawableViews()){
 String id=d.getId();
 if(!id.matches("(Tip_)?Hair_(Short|Temple|Bang).*"))continue;
 if(job>=7&&job<=9&&!id.endsWith(t==23?"_L":"_R"))continue;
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
 boolean ear=job>=7&&job<=9;
 double edge=min(min(u-2,w-u-3),min(v-2,h-v-3));
 a=min(1,edge/(ear?26.:17.));
 if(ear){
 // Blend into the surrounding hair. Retain the existing inner ear.
 double ex=t==23?489:269;
 double r=hypot((xx-ex)/36.,(yy-309)/46.);
 if(job!=9)a*=min(1,max(0,(r-.52)*1.65));
 if(job==7)a*=min(1,max(0,(xx-426)/20.));
 else a*=min(1,max(0,(330-xx)/17.));
 if(!hl&&!bl&&!near(hb[t],j,5))continue;
 if(!hl&&!bl&&!skin(c))continue;
 }else{
 // Use only the hair and its edge above the brow.
 if(!hl&&!bl&&!near(hb[t],j,5))continue;
 if(!hl&&!skin(c)&&!bl)continue;
 if(job>=4)a*=min(1,max(0,(254-yy)/23.));
 else a*=min(1,max(0,(234-yy)/14.));
 }
 if(a<.005)continue;
 // Preserve visible light and skin openings shared with the artwork.
 for(int i=t-span+1;i<t+span;i++){
 double f=strength(i,t,span);if(f<.055)continue;
 var shift=interp(path,nx,ny,(u+.5)/w,(v+.5)/h,i);
 int l=j+(int)round(shift[0])+W*(int)round(shift[1]);
 if(hl){
 for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int n=l+W*dy+dx;
 if(flags(ha[i],n)!=0&&flags(hb[i],n)!=0&&(skin(live[i][n])||(live[i][n]>>16&255)>145))a=0;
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
 float opacity=(float)(strength(i,t,span)*(job<=6?.99:.94));
 if(t==15&&i==14)opacity=.969f;
 var f=new CArtMeshForm(d,order,opacity,shape,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 bind(m,d.getKeyformGridSource(),guid,ids);m.getRootPart().addChild(d,-1);
 }}
 core=null;m.setup();
 var d1=(CArtMeshSource)m.getArtMeshSource(new CDrawableId("Lock39_15_1"));
 var d2=(CArtMeshSource)m.getArtMeshSource(new CDrawableId("Lock39_15_4"));
 d1.getKeyforms().get(14).setOpacity(1f);d2.getKeyforms().get(14).setOpacity(1f);
 try(var log=new PrintWriter(new File(dir,"ramps.csv"))){
 log.println("frame,opacity,hair,skin,gap,step,selected");
 for(int i:new int[]{12,13,80,81}){
 int center=i<20?15:78;
 var main=(CArtMeshSource)m.getArtMeshSource(new CDrawableId(i<20?"Lock39_15_1":"Lock39_78_9"));
 var other=i<20?d2:main;
 float initial=main.getKeyforms().get(i).getOpacity();
 double best=1e12;float chosen=0;
 var ref=new BufferedImage(W,H,2);ref.setRGB(0,0,W,H,art[i],0,W);
 var baseline=new BufferedImage(W,H,2);baseline.setRGB(0,0,W,H,live[i],0,W);
 var a=sample(ref,baseline,null)[4];
 for(float value:new float[]{0,.025f,.05f,.09f,.13f,.18f,.24f,.30f,.38f,.46f,.54f,.62f,.70f,.78f,.86f}){
 if((i==12||i==81)&&value>.18)continue;
 if(i==80&&value>.48)continue;
 main.getKeyforms().get(i).setOpacity(value);other.getKeyforms().get(i).setOpacity(value);
 var model=m.createModelInstance(RenderType.NORMAL);
 var ps=model.getParameterSet();ps.setValue(new CParameterId("ParamBoneFrame"),398+i);
 var img=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),u->kotlin.Unit.INSTANCE).getJBufferedImage().getSubimage(378,137,W,H);
 var v=sample(ref,img,null)[4];model.dispose();
 double score=v[6]-a[6]+.15*(v[0]-a[0])+.10*(v[1]-a[1])+210*abs(initial-value);
 if(v[6]>a[6]+1||v[0]>a[0]+1||v[1]>a[1]+1)score+=1e7;
 log.println(i+","+value+","+v[0]/9+","+v[1]/9+","+v[6]/9+","+abs(initial-value)+",false");log.flush();
 if(score<best){best=score;chosen=value;}
 }
 main.getKeyforms().get(i).setOpacity(chosen);other.getKeyforms().get(i).setOpacity(chosen);
 log.println(i+","+chosen+",,,,"+abs(initial-chosen)+",true");log.flush();
 }}
 art=null;live=null;ha=null;hb=null;m.setup();if(!m.saveModel(new File(dir,"NagiBoneAutoV1.cmo3"),false))throw new IOException();
 }
 static boolean near(boolean[] a,int j,int r){for(int d=0;d<=r;d++)if(a[j-d]||a[j+d]||a[j-d*W]||a[j+d*W])return true;return false;}
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
