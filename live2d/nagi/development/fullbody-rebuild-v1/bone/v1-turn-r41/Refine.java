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
 static void bind(CModelSource m,Object grid,CParameterGuid guid,List<CFormGuid> ids)throws Exception{
 float[] keys=new float[97];for(int i=0;i<97;i++)keys[i]=398+i;
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);}
 static File dir;
 static int[][] art=new int[97][],live=new int[97][];
 static boolean[][] ha=new boolean[97][],hb=new boolean[97][];
 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+137)/.75);}

 static double ramp(double t){t=max(0,min(1,t));return t*t*(3-2*t);}
 static double mix(double a,double b,double f){return a+(b-a)*f;}
 static double[] interp(int[] ts,double[] values){
 double[] a=new double[97],b=a.clone();
 for(int i=0,j=1;i<=96;i++){while(i>ts[j])j++;
 a[i]=mix(values[j-1],values[j],(i-ts[j-1])/(double)(ts[j]-ts[j-1]));}
 for(int i=0;i<=96;i++){double w=0;for(int k=-3;k<=3;k++){
 double q=exp(-k*k/3.0);b[i]+=a[max(0,min(96,i+k))]*q;w+=q;}b[i]/=w;}
 b[0]=values[0];b[96]=values[values.length-1];return b;}
 static void build()throws Exception{
 var m=CModelSource.Companion.a(new File(dir,"../v1-turn-r39/NagiBoneAutoV1.cmo3"),false);
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var rows=Files.readAllLines(dir.toPath().resolve("frames.csv"));
 var parts=Files.readAllLines(dir.toPath().resolve("../v1-turn-r39/parting.csv"));
 var fore=Files.readAllLines(dir.toPath().resolve("../v1-turn-r39/forehead.csv"));
 int[] keys=new int[35];double[] cx0=new double[35],ax=new double[35],ay=new double[35];
 for(int i=0,j=0;i<97;i++){
 if(!rows.get(i+1).split(",")[3].equals("0"))continue;
 var q=fore.get(1+i*3).split(",");
 keys[j]=i;cx0[j]=Double.parseDouble(parts.get(1+i*3).split(",")[5]);ax[j]=Double.parseDouble(q[3]);ay[j]=Double.parseDouble(q[4]);j++;}
 var crown=interp(keys,cx0);var apex=interp(keys,ax);var height=interp(keys,ay);
 double[] join=interp(new int[]{0,19,21,22,23,26,30,32,35,96},new double[]{0,0,0,18,28,27,28,24,0,0});
 for(int i=0;i<97;i++){
 double a=exp(-pow((i-13)/1.35,2)),b=exp(-pow((i-34)/1.7,2)),c=exp(-pow((i-65)/2.,2));
 apex[i]+=6*a+8*b-11*c;height[i]-=3*(a+b+c);}
 // Calibrate the visible fork against measured left/right motion, fading before the forehead.
 double[] adjust=interp(new int[]{0,15,19,23,29,31,34,38,62,65,68,70,72,75,78,80,83,96},new double[]{0,0,-1,-3.6,-2.6,-3,0,1,0,1,8,11.5,13,10,10,4,0,0});
 for(int i=0;i<97;i++){
 crown[i]+=adjust[i];
 if(i>=30&&i<=37)crown[i]+=new double[]{0,1,3,4,1,-2,-1,0}[i-30];
 }
 // Distribute the abrupt appearance of the two local corrections over the approach.
 for(String id:List.of("Lock39_15_1","Lock39_15_4")){
 var d=(CArtMeshSource)m.getArtMeshSource(new CDrawableId(id));
 for(int i=12;i<=15;i++)d.getKeyforms().get(i).setOpacity(new float[]{.11f,.43f,.83f,.99f}[i-12]);}
 try(var log=new PrintWriter(new File(dir,"tracks.csv"))){
 log.println("frame,crownX,apexX,apexY,weight");
 for(int i=0;i<97;i++)log.println(i+","+crown[i]+","+apex[i]+","+height[i]+","+ramp(min(i,96-i)/5.));}
 // art frame, left, top, width, height, crown reference, forehead reference and Y
 int[][] cuts={{0,256,0,283,127,397,447,138},{3,313,56,220,172,404,438,138},{23,258,54,200,175,369,359,142},{72,370,54,203,175,445,525,159},{15,313,177,19,34,0,0,0},{64,483,146,29,36,0,0,0}};
 for(int job=0;job<6;job++){
 var a0=cuts[job];int t=a0[0],x=a0[1],y=a0[2],w=a0[3],h=a0[4],order=601+job;
 int nx=22,ny=18;String name=job>=4?"Join41_"+t:"Part40_"+new String[]{"Crown","Front","TurnLeft","TurnRight"}[job];
 var ref=ImageIO.read(new File(dir,"../v1-turn-r13/hair-art/"+rows.get(1+t).split(",")[2]+"-plain.png"));
 var img=new BufferedImage(w,h,2);
 for(int u=1;u<w-1;u++)for(int v=1;v<h-1;v++){
 double xx=x+u,yy=y+v,rel=xx-a0[6];
 double alpha;
 if(job==4){
 alpha=ramp((5-abs(xx-321))/3)*ramp((14-abs(yy-193))/8);
 }else if(job==5){
 alpha=ramp((9-abs(xx-496))/5)*ramp((14-abs(yy-163))/8);
 }else if(job==0){
 // Stay inside the silhouette in all head orientations.
 double width=min(116,14*sqrt(yy));
 alpha=ramp((width-abs(xx-397))/18)*ramp((yy-11)/8)*ramp((126-yy)/34);
 }else{
 double left=mix(x+2,a0[6]-(job==3?63:job==1?56:59),ramp((yy-83)/75));
 double right=min(x+w-2,a0[6]+(job==3?46:86));
 alpha=ramp((xx-left)/21)*ramp((right-xx)/19)*ramp((yy-55)/41)*ramp((y+h-yy)/28);
 if(yy>151&&rel<0)alpha*=ramp((rel+54-16*exp(-pow((yy-179)/14,2)))/17);
 }
 int c=ref.getRGB(x+u,y+v);
 if(yy<120 && (c>>16&255)>120)alpha=0;
 if(job==3)alpha*=ramp((min(564,390+14*sqrt(yy))-xx)/18);
 if(job==2)alpha*=ramp((xx-max(227,390-14*sqrt(yy)))/19);
 if(job==1)alpha*=ramp((min(514,390+15*sqrt(yy)-55)-xx)/19)*ramp((xx-max(305,390-15*sqrt(yy)+64))/19);
 if(alpha>0)img.setRGB(u,v,((int)round(255*alpha)<<24)|(c&0xffffff));}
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

 for(int l=0;l<shape.length;l+=2){
 double yy=y+h*uv[l+1];
 double bend=ramp((yy-49)/87);
 double off=mix(crown[i]-a0[5],apex[i]-a0[6],bend);
 if(job==0){
 double dx=(crown[i]-397)*ramp((yy-6)/16)+ramp((yy-58)/96)*((apex[i]-447)-(crown[i]-397));
 double radius=max(abs(dx)+14,min(139,16*sqrt(yy))-13);
 off=dx*max(0,1-max(0,abs(x+w*uv[l]-397)-13)/radius);}
 if(job>0)off+=(-5.6*exp(-pow((i-14)/.69,2))+4.7*exp(-pow((i-64)/.75,2)))*exp(-pow((yy-158)/31,2));
 // Smooth upper flow separately without disturbing the forehead aperture.
 if((job==1||job==2)&&i>=30&&i<=37)
 off+=new double[]{0,1,3,5,-1,-3,-2,0}[i-30]*(1-ramp((yy-87)/43));
 if(job==2)off+=join[i]*ramp((yy-174)/49);
 if(job>=4)continue;
 shape[l]+=off/.75;
 if(job>0)shape[l+1]+=((height[i]-a0[7])*ramp((yy-81)/52)*(1-ramp((yy-161)/65)))/.75;
 }
 double fade=ramp(min(i,96-i)/5.);
 double left=ramp((420-apex[i])/43),right=ramp((apex[i]-458)/48);
 double weight=switch(job){case 0->1;case 1->1-pow(max(left,right),3);case 2->left;default->right;};
 if(job==4)weight=ramp(1-abs(i-15)/1.55);
 if(job==5)weight=ramp(1-abs(i-64)/1.35);
 if(job==0&&i>=31&&i<=37)weight*=1-.22*exp(-pow((i-34)/1.65,2));
 float opacity=(float)(fade*weight);
 var f=new CArtMeshForm(d,order,opacity,shape,CoordType.Companion.b());
 f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);ids.add(f.getGuid());}
 bind(m,d.getKeyformGridSource(),guid,ids);m.getRootPart().addChild(d,-1);

 }
 m.setup();if(!m.saveModel(new File(dir,"NagiBoneAutoV1.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{dir=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
