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

public class Sculpt extends Audit {
 static File dir;
 static int[] times=new int[35];
 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+137)/.75);}
 static int[][] base=new int[193][];
 static BitSet[] open=new BitSet[193];
 static String[] names={"BangLong_C","ShortSide_R","ShortSide_L","Brow"};
 static Map<String,double[][]> track=new TreeMap<>();
 static double ramp(double t){t=max(0,min(1,t));return t*t*(3-2*t);}
 static int[] read(File f)throws Exception{return ImageIO.read(f).getRGB(0,0,W,H,null,0,W);}
 static double clamp(double x,double a){return max(-a,min(x,a));}
 static void build()throws Exception{
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=0,j=0;i<=96;i++)if(rows.get(i+1).endsWith(",0"))times[j++]=i;
 for(String row:Files.readAllLines(new File(dir,"../v1-turn-r53/audit/track.csv").toPath()).subList(1,3439)){
 var p=row.split(",");var seq=track.computeIfAbsent(p[0],n->new double[193][3]);int k=Integer.parseInt(p[1]);
 seq[k]=new double[]{Double.parseDouble(p[7]),Double.parseDouble(p[8]),Double.parseDouble(p[5])};}

 byte[][] masks=new byte[193][];for(int f=0;f<=192;f++)masks[f]=Files.readAllBytes(Path.of("mask"+f));
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r53/NagiV1R53.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 try(var out=new PrintWriter(new File(dir,"parts.csv"))){
 out.println("id,ref,frame,x,y,width,height,activePixels");
 for(int i=1;i<34;i++){
 String ref=rows.get(times[i]+1).split(",")[2];
 int[] ar=read(new File(dir,"../v1-turn-r13/hair-art/"+ref+"-plain.png"));
 int t=2*times[i],start=2*times[i-1],end=2*times[i+1];

 for(int k=0;k<4;k++){
 boolean left=k%2==0,edge=k>=2;
 String suffix=left?"_R":"_L";
 String name="Detail51_R54_"+(edge?"Bang":"Short")+suffix+"_"+times[i];
 var fr=track.get("BangOuter"+suffix);var sh=track.get("Temple"+suffix);
 double[] path=new double[193],slope=new double[193];
 BitSet spots=new BitSet();
 int minX=780,minY=440,maxX=0,maxY=0;
 for(int f=start+1;f<end;f++){
 double dx=clamp(fr[f][0]-fr[t][0],22),ds=clamp(sh[f][0]-sh[t][0],22);
 path[f]=.58*dx+.42*ds;slope[f]=clamp((ds-dx)/130,.048);
 for(int yy=125;yy<365;yy++)for(int xx=left?150:420;xx<(left?360:630);xx++){
 if(masks[f][yy*W+xx]!=1)continue;
 int u=xx-(int)round(path[f]+slope[f]*(yy-246));if(!hair(ar[yy*W+u]))continue;
 spots.set(yy*W+u);minX=min(minX,u);maxX=max(maxX,u);minY=min(minY,yy);maxY=max(maxY,yy);
 }}
 if(spots.cardinality()<5)continue;
 int x=minX-6,y=minY-6,w=maxX-minX+13,h=maxY-minY+13,nx=2,ny=2;
 var img=new BufferedImage(w,h,2);int count=0;
 for(int b=1;b<h-1;b++)for(int a=1;a<w-1;a++){
 int xx=x+a,yy=y+b,j=yy*W+xx,c=ar[j];if(!hair(c)||(c>>>24)<250)continue;
 double best=6;
 for(int v=-4;v<=4;v++)for(int u=-4;u<=4;u++)if(spots.get(j+u+v*W))best=min(best,hypot(u,v));
 if(best>4)continue;
 int inward=left?1:-1,depth=0;
 while(depth<12&&hair(ar[j+inward*depth]))depth++;
 double alpha=ramp((4.5-best)/3.2)*(edge?ramp((11-depth)/5.):ramp((depth-1)/4.));
 for(int f=start+1;f<end&&alpha>0;f++){
 int u=j+(int)round(path[f]+slope[f]*(yy-246));
 for(int off=-1;off<=1;off++)for(int l=-1;l<=1;l++)if(masks[f][u+off+l*W]<0)alpha=0;
 }
 if(alpha<.02)continue;
 img.setRGB(a,b,((int)round(alpha*255)<<24)|(c&0xffffff));count++;
 }
 if(count<3)continue;
 out.println(name+","+ref+","+times[i]+","+x+","+y+","+w+","+h+","+count);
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




 var warp=new CWarpDeformerSource(m);warp.setId(new CDeformerId("Seam54_"+name));warp.setLocalName("Seam54_"+name);
 warp.setRow(2);warp.setCol(2);
 var wids=new ArrayList<CFormGuid>();
 var ids=new ArrayList<CFormGuid>();float[] keys=new float[end-start+1];
 for(int f=start;f<=end;f++){
 keys[f-start]=398+f*.5f;
 var shape=uv.clone();var points=xy.clone();
 for(int u=0;u<points.length;u+=2)points[u]+=(path[f]+slope[f]*(y+h*uv[u+1]-246))/.75;
 var wf=new CWarpDeformerForm();wf.setPositions(points);wf.setGuid(new CFormGuid(UUID.randomUUID()));warp.getKeyforms().add(wf);wf.setup(m,warp);wids.add(wf.getGuid());
 double v=f<t?(f-start)/(double)(t-start):(end-f)/(double)(end-t);
 float opacity=(float)min(.995,1.22*ramp(v));
 if(f<3||f>189)opacity=0;var form=new CArtMeshForm(d,1800+k,opacity,shape,CoordType.Companion.b());
 form.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(form);form.setup(m,d);ids.add(form.getGuid());}
 var grid=d.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);

 var wg=warp.getKeyformGridSource();wg.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(wg,m,List.of(new kotlin.Pair<>(guid,keys)),wids);
 m.getRootPart().addChild(warp,-1);d.setTargetDeformerGuid(warp.getGuid());
 m.getRootPart().addChild(d,-1);
 }}}
 m.setup();if(!m.saveModel(new File(dir,"NagiV1R54.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
