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

public class Detail extends Audit {
 static File dir;
 static int[] times=new int[35];
 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+137)/.75);}
 static final int[][] tiles={{215,0,350,146},{145,167,172,301},{463,167,172,301},{87,421,177,238},{516,421,177,238},{158,671,175,256},{447,671,175,256}};
 static final String[] names={"Crown","EarL","EarR","BackL","BackR","EndL","EndR"};
 static int[][] base=new int[193][];
 static int[] read(File f)throws Exception{return ImageIO.read(f).getRGB(0,0,W,H,null,0,W);}
 static boolean solid(int c){return (c>>>24)>249&&(c>>16&255)<146&&(c>>8&255)<149&&(c&255)>(c>>16&255)+8;}
 static boolean layer(int c){int r=c>>16&255;return (c>>>24)>193&&r<145&&(c>>8&255)<150&&(c&255)>r+2;}
 static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
 static double[] travel(int i,int k,int[] box){
 int x=box[0],y=box[1],w=box[2],h=box[3],start=2*times[i-1],end=2*times[i+1],t=2*times[i];
 double[] path=new double[193];var p=base[t];
 for(int n=start;n<=end;n++){
 if(n==t)continue;double best=1e20;
 var q=base[n];int range=k==0?20:k<=2?16:11;
 for(int delta=-range;delta<=range;delta++){
 double err=0;int count=0;
 for(int yy=y+6;yy<y+h-6;yy+=3)for(int xx=x+6;xx<x+w-6;xx+=3){
 int j=yy*W+xx;if(!solid(p[j]))continue;
 int v=q[j+delta];err+=solid(v)?min(35,abs((p[j]>>8&255)-(v>>8&255))):32;count++;}
 double loss=err/max(1,count)+.016*delta*delta;
 if(loss<best){best=loss;path[n]=delta;}}
 }
 double[] smooth=path.clone();
 for(int n=start+1;n<end;n++)if(n!=t)smooth[n]=.25*path[n-1]+.5*path[n]+.25*path[n+1];
 return smooth;
 }
 static int count;
 static double protect(int k,int x,int y,int f){
 if(k!=6)return 0;
 if(f>=26&&f<=35)return ramp((29-hypot(x-594,y-701))/9.);
 if(f>=87)return ramp((31-min(hypot(x-536,y-875),hypot(x-582,y-763)))/9.);
 return 0;
 }
 static BufferedImage cut(int i,int k,int[] box,int[] ar,double[] path){
 int x=box[0],y=box[1],w=box[2],h=box[3],start=2*times[i-1],end=2*times[i+1],t=2*times[i];
 var im=new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);count=0;
 for(int b=0;b<h;b++)for(int a=0;a<w;a++){
 int xx=x+a,yy=y+b,j=yy*W+xx,c=ar[j];
 if(yy<1||!layer(c)||!layer(base[t][j]))continue;
 double alpha=ramp(min(min(a,w-1-a),min(k==0?16:b,h-1-b))/13.);
 if(k==1||k==2){
 if(yy<328)alpha*=ramp((abs(xx-390)-139)/31.);
 if(yy>374)alpha*=ramp((abs(xx-390)-65)/16.);
 }
 if(k==0)alpha*=ramp(yy/2.);
 if(k==6&&times[i]<=6){
 // Keep the narrow highlight visible through the early turn, including subframes.
 for(int f=start+1;f<end;f++)if(f==11)alpha*=ramp((hypot(xx+path[f]-528,yy-777)-2)/4.);
 }
 if(alpha<=0)continue;
 double margin=4;
 for(int f=start+1;f<end&&margin>0;f++){
 int u=j+(int)round(path[f]);
 for(int r=0;r<margin;r++){
 int dy=r*W;if(yy<r){margin=r;break;}
 if(f<4||f>188)continue; if(!layer(base[f][u-r])||!layer(base[f][u+r])||!layer(base[f][u-dy])||!layer(base[f][u+dy]))margin=r;
 }}
 if(margin<1)continue;
 double safe=protect(k,xx,yy,times[i]);
 alpha*=safe*ramp(margin/2.5)+(1-safe)*ramp(margin/(k==0?1.15:k<=2?1.3:k>=5?1.55:2.5));

 im.setRGB(a,b,(c&0xffffff)|((int)round(255*alpha)<<24));
 }
 int[] dist=new int[w*h];
for(int l=0;l<dist.length;l++)dist[l]=(im.getRGB(l%w,l/w)>>>24)>0?8:0;
for(int l=w;l<dist.length;l++)dist[l]=min(dist[l],1+min(dist[l-1],dist[l-w]));
for(int l=w*h-w-1;l>=0;l--)dist[l]=min(dist[l],1+min(dist[l+1],dist[l+w]));
for(int l=0;l<dist.length;l++)if(dist[l]>0){
 int c=im.getRGB(l%w,l/w);
 double safe=protect(k,x+l%w,y+l/w,times[i]);
 double matte=(safe*ramp(dist[l]/3.)+(1-safe)*ramp(dist[l]/(k>=5?1.85:k==0?1.35:k<=2?1.7:4.)))*(i==1?.36:i==33?.26:1);
 int alpha=(int)round((c>>>24)*matte);
 int j=(y+l/w)*W+x+l%w;
 if(k==3||k==4||k==0||k>=5){
 int b0=base[t][j];double blend=(1-safe)*(k==3||k==4?.14:k==0?.02:.02)*ramp((dist[l]-2)/4.)*ramp((abs((c>>8&255)-(b0>>8&255))-10)/32.);
 for(int shift:new int[]{0,8,16}){int v=(c>>shift)&255;c=(c&~(255<<shift))|((int)round(v+blend*(((b0>>shift)&255)-v))<<shift);}
 }
 if(alpha>13)count++;
 im.setRGB(l%w,l/w,(alpha<<24)|(c&0xffffff));}
 return im;}
 static void build()throws Exception{
 for(int k=0;k<=192;k++)base[k]=read(new File(System.getProperty("base50"),k%2==0?"ZoomHair"+(398+k/2)+".png":"mid50_"+k/2+".png"));
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 for(int i=0,j=0;i<=96;i++)if(rows.get(i+1).endsWith(",0"))times[j++]=i;
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r50/NagiV1R49.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 try(var out=new PrintWriter(new File(dir,"parts.csv"));var sizes=new PrintWriter(new File(dir,"source-size.csv"))){
 sizes.println("id,width,height");
 for(var d:m.getAllArtMeshes()){
 var im=d.getTextureInputExtension().getModelImageInput().getModelImage();
 sizes.println(d.getId()+","+im.getWidth()+","+im.getHeight());}
 out.println("id,ref,frame,x,y,width,height,activePixels");
 for(int i=1;i<34;i++){
 String ref=rows.get(times[i]+1).split(",")[2];
 int[] ar=read(new File(dir,"../v1-turn-r13/hair-art/"+ref+"-plain.png"));
 for(int k=0;k<tiles.length;k++){
 int[] box=tiles[k];int x=box[0],y=box[1],w=box[2],h=box[3],nx=4,ny=6;
 String name="Detail51_"+names[k]+"_"+times[i];
 var path=travel(i,k,box);
 var img=cut(i,k,box,ar,path);
 if(count<100)throw new Error(name+" "+count);out.println(name+","+ref+","+times[i]+","+x+","+y+","+w+","+h+","+count);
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

 int start=2*times[i-1],end=2*times[i+1],t=2*times[i];
 float[] keys=new float[end-start+1];
 for(int f=start;f<=end;f++){
 keys[f-start]=398+f*.5f;
 var shape=xy.clone();
 for(int u=0;u<shape.length;u+=2)shape[u]+=path[f]/.75;
 double v=f<t?(f-start)/(double)(t-start):(end-f)/(double)(end-t);
 float opacity=(float)(min(.98,.975*ramp(v)*(f<t?1:1+.55*(1-v))));
 if(f<4||f>188)opacity=0;var form=new CArtMeshForm(d,1000+i*8+k,opacity,shape,CoordType.Companion.b());
 form.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(form);form.setup(m,d);ids.add(form.getGuid());}
 var grid=d.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
 m.getRootPart().addChild(d,-1);
 }}}
 m.setup();if(!m.saveModel(new File(dir,"NagiV1R52.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
