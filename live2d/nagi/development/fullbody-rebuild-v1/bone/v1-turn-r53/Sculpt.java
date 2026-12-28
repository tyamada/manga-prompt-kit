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
 static void bend(CModelSource m)throws Exception{
 try(var log=new PrintWriter(new File(dir,"bend.csv"))){
 log.println("lock,frame,scale,oldY,goal");
 for(var def:m.getAllDeformers()){
 String id=def.getId().toString();
 if(!id.matches("W42_Tip_Hair_(ShortSide|ShortEar|Temple)_[LR]"))continue;
 var warp=(CWarpDeformerSource)def;String name=id.substring(13);var seq=track.get(name);
 if(seq==null)throw new Error(name);
 boolean side=name.contains("ShortSide"),ear=name.contains("Ear");
 for(int i=1;i<96;i++){
 int k=i*2;var pt=seq[k];double y=pt[1],avg=0,weight=0;
 for(int j=max(1,k-12);j<=min(191,k+12);j++){double a=exp(-pow((j-k)/6.,2)*.5);avg+=seq[j][1]*a;weight+=a;}
 double target=side?378:ear?(name.endsWith("L")?347:367):358;
 double change=(avg/weight-y)*.68+(target-y)*(side?.24:ear?.23:.29);
 double scale=clamp(change/(pt[2]-(side?19:12)),side?.103:ear?.09:.31)*ramp(min(i,96-i)/5.);
 var form=warp.getKeyforms().get(i);var p=form.getPositions().clone();
 for(int j=1;j<p.length;j+=2)p[j]+=scale*max(0,p[j]-(side?30:ear?22:15));
 form.setPositions(p);log.println(name+","+i+","+scale+","+y+","+(y+change));
 }}}
 }
 static void build()throws Exception{
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=0,j=0;i<=96;i++)if(rows.get(i+1).endsWith(",0"))times[j++]=i;
 for(String row:Files.readAllLines(new File(dir,"../v1-turn-r52-audit/track.csv").toPath()).subList(1,3439)){
 var p=row.split(",");var seq=track.computeIfAbsent(p[0],n->new double[193][3]);int k=Integer.parseInt(p[1]);
 seq[k]=new double[]{Double.parseDouble(p[7]),Double.parseDouble(p[8]),Double.parseDouble(p[5])};}
 for(int k=0;k<193;k++){
 var im=base[k]=read(new File(System.getProperty("prior"),Baseline.file(k)));boolean[] hair=new boolean[im.length];open[k]=new BitSet();
 for(int j=0;j<im.length;j++)hair[j]=hair(im[j]);
 for(int j=110*W;j<448*W;j++)if((skin(im[j])||(im[j]>>>24)<110||((im[j]>>16)&255)>145)&&flags(hair,j)!=0)open[k].set(j);
 }
 var protectedPoints=new ArrayList<int[]>();
 for(String l:Files.readAllLines(dir.toPath().resolve("protect.csv")))if(!l.startsWith("half"))protectedPoints.add(Arrays.stream(l.split(",")).mapToInt(Integer::parseInt).toArray());
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r52/NagiV1R52.cmo3"),false);bend(m);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 try(var out=new PrintWriter(new File(dir,"parts.csv"))){
 out.println("id,ref,frame,x,y,width,height,activePixels");
 for(int i=1;i<34;i++){
 String ref=rows.get(times[i]+1).split(",")[2];
 int[] ar=read(new File(dir,"../v1-turn-r13/hair-art/"+ref+"-plain.png"));
 int t=2*times[i],start=2*times[i-1],end=2*times[i+1];
 for(int k=0;k<4;k++){
 boolean center=k==0,brow=k==3;
 var seq=track.get(brow?names[0]:names[k]);int anchor=(int)round(seq[t][0]);
 int x=anchor-(center?40:brow?106:67),y=center?261:brow?132:300,w=center?87:brow?226:134,h=center?60:brow?132:119,nx=4,ny=6;
 String name="Detail51_R53_"+names[k]+"_"+times[i];double[] path=new double[193];
 for(int f=max(start,1);f<=min(end,191);f++)path[f]=clamp(seq[f][0]-seq[t][0],26);
 var spots=new ArrayList<double[]>();
 for(int[] p:protectedPoints)if(p[0]>start&&p[0]<end&&p[2]>=y-10&&p[2]<y+h+10&&abs(p[1]-anchor)<w)spots.add(new double[]{p[1]-path[p[0]],p[2]});
 var img=new BufferedImage(w,h,2);int count=0;
 for(int b=0;b<h;b++)for(int a=0;a<w;a++){
 int xx=x+a,yy=y+b,j=yy*W+xx,c=ar[j],orig=base[t][j];if((c>>>24)<245||(orig>>>24)<245)continue;
 if(((c>>16)&255)>241&&Math.abs((c&255)-(c>>16&255))<12)continue;
 double alpha=ramp(min(min(a,w-1-a),min(b,h-1-b))/9.);
 if(center){
 alpha*=ramp((30-abs(xx-anchor))/12.)*ramp((yy-266)/15.);
 if(!hair(c)&&!hair(orig)&&!skin(c))continue;
 if(!hair(c)&&yy<284)continue;
 }else{
 if(brow)alpha*=ramp((224-yy)/17.)*ramp((yy-134)/15.);
 else {
 double inward=(xx-anchor)*(k==1?1:-1);
 double avoidEye=ramp((inward-4)/16.);
 alpha*=ramp((yy-300-21*avoidEye)/21.);
 }
 }
 if(alpha==0)continue;
 for(int f=start+1;f<end;f++){
 int u=j+(int)round(path[f]);int v=base[f][u];
 if((v>>>24)<230){alpha=0;break;}
 }
 if(!center){
 double zone=1;
 if(brow)zone=ramp((min(a,w-a)-2)/17.);
 else zone=ramp(min(min(a,w-1-a),min(b,h-1-b))/23.);
 alpha*=zone;
 }
 for(var p:spots)alpha*=ramp((hypot(xx-p[0],yy-p[1])-2.1)/5.5);
 if(alpha<.02)continue;
 img.setRGB(a,b,((int)round(alpha*255)<<24)|(c&0xffffff));count++;
 }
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



 var ids=new ArrayList<CFormGuid>();


 float[] keys=new float[end-start+1];
 for(int f=start;f<=end;f++){
 keys[f-start]=398+f*.5f;
 var shape=xy.clone();
 for(int u=0;u<shape.length;u+=2)shape[u]+=path[f]/.75;
 double v=f<t?(f-start)/(double)(t-start):(end-f)/(double)(end-t);
 float opacity=(float)(min(.98,.975*ramp(v)*(f<t?1:1+.55*(1-v))));
 if(f<4||f>188)opacity=0;var form=new CArtMeshForm(d,1500+i*8+k,opacity,shape,CoordType.Companion.b());
 form.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(form);form.setup(m,d);ids.add(form.getGuid());}
 var grid=d.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
 m.getRootPart().addChild(d,-1);
 }}}
 m.setup();if(!m.saveModel(new File(dir,"NagiV1R53.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
