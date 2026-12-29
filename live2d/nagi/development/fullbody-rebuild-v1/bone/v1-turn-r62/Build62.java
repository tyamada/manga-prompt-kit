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
class Build62{
 static CModelSource m;
 static File dir;
 static double[][][] arcs={{{18,62,16},{31,70,20},{42,85,22},{45,104,18},{44,118,15}},{{29,66,-4},{44,81,-8},{52,106,-10},{51,130,-6},{44,153,6},{43,171,6}}};
 static double[] yaw=new double[193];
 static double[][] anchor=new double[4][193];
 static PrintWriter log;
 static double ramp(double v){v=min(1,max(0,v));return v*v*(3-2*v);}
 static float cx(double x){return (float)(1024+(x-390)/.75);}
 static float cy(double y){return (float)((y+90)/.75);}
 static double sample(int g,double y,int c){
 var p=arcs[g];int j=1;while(j<p.length-1&&y>p[j][1])j++;
 var a=p[j-1];var b=p[j];return a[c]+(b[c]-a[c])*(y-a[1])/(b[1]-a[1]);}
 static double py(int g,double v){return g==0?62+45*v:66+105*v;}
 static double project(int i,double v,double t){double y=py(i/2,v);return 390+3*((i%2*2-1)*sample(i/2,y,0)*cos(t)+sample(i/2,y,2)*sin(t));}
 static CWarpDeformerSource rig(int i,CWarpDeformerSource parent)throws Exception{
 var w=new CWarpDeformerSource(m);String name=i<0?"Root62_Crown":"Root62_"+id(i);
 w.setId(new CDeformerId(name));w.setLocalName(name);if(parent!=null)w.setTargetDeformerGuid(parent.getGuid());
 int nx=2,ny=i<0?2:16;w.setRow(ny);w.setCol(nx);
 var ids=new ArrayList<CFormGuid>();float[] keys=new float[193];
 for(int k=0;k<=192;k++){
 keys[k]=398+k*.5f;double t=yaw[k],shift=18*sin(t);
 var form=new CWarpDeformerForm();var a=new float[2*(nx+1)*(ny+1)];
 for(int b=0;b<=ny;b++)for(int j=0;j<=nx;j++){
 int idx=2*(b*(nx+1)+j);double u=j/(double)nx,v=b/(double)ny;
 if(i<0){a[idx]=cx(100+580*u+shift);a[idx+1]=cy(30+540*v);}
 else{
 double x=project(i,v,t)+(anchor[i][k]-project(i,1,t))*ramp((v-.24)/.76);
 double wid=(i<2?37:46)*(1-.12*abs(sin(t)))*(.22+.78*ramp(v*3));
 double y=py(i/2,v);
 a[idx]=(float)((x+(u-.5)*wid-shift-100)/580);a[idx+1]=(float)((y*3-120)/540);
 if(j==1)log.println(k+","+id(i)+","+b+","+x+","+(y*3-90)+","+wid+","+project(i,v,t));}}
 form.setPositions(a);form.setGuid(new CFormGuid(UUID.randomUUID()));w.getKeyforms().add(form);form.setup(m,w);ids.add(form.getGuid());}
 var guid=m.getAllParameters().stream().filter(p->p.getId().toString().equals("ParamBoneFrame")).findFirst().get().getGuid();
 var grid=w.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
 m.getRootPart().addChild(w,-1);return w;}
 static String id(int i){return (i<2?"Short_":"Long_")+(i%2==0?"R":"L");}
 static void add(String name,BufferedImage img,int x,int y,CWarpDeformerSource warp)throws Exception{
 int w=img.getWidth(),h=img.getHeight(),nx=4,ny=32;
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
 d.setTargetDeformerGuid(warp.getGuid());
 var ids=new ArrayList<CFormGuid>();float[] keys={397,398,494,495};
 for(float key:keys){
 var form=new CArtMeshForm(d,2,key==397||key==495?0f:1f,uv.clone(),CoordType.Companion.c());
 form.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(form);form.setup(m,d);ids.add(form.getGuid());}
 var grid=d.getKeyformGridSource();
 grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(guid,keys)),ids);
 var mask=m.getAllArtMeshes().stream().filter(p->p.getId().toString().equals("Inner60_BodyMask")).findFirst().get().getGuid();
 d.getClipGuidList().add(mask);d.setInvertClippingMask(true);m.getRootPart().addChild(d,-1);}
 public static void main(String[] args)throws Exception{
 dir=new File(args[0]);var rows=Files.readAllLines(dir.toPath().resolve("../../skeleton/turn-v3/angles.csv"));
 for(int f=0;f<97;f++){yaw[f*2]=toRadians(Double.parseDouble(rows.get(f+1).split(",")[3]));if(f>0)yaw[2*f-1]=(yaw[2*f]+yaw[2*f-2])/2;}
 for(String s:Files.readAllLines(dir.toPath().resolve("../v1-turn-r61/audit/layers.csv"))){
 var a=s.split(",");for(int i=0;i<4;i++)if(a[2].equals("Hair_"+id(i).replace("_","Root_")))anchor[i][Integer.parseInt(a[0])]=(Double.parseDouble(a[4])+Double.parseDouble(a[6]))/2;}
 var im=ImageIO.read(new File(dir,"../../artwork/N0278/hair-8views-v14/stack/front.png"));
 m=CModelSource.Companion.a(new File(dir,"../v1-turn-r61/NagiV1R61.cmo3"),false);
 log=new PrintWriter(new File(dir,"audit/warp.csv"));log.println("k,lock,row,x,y,width,rigidX");
 var parent=rig(-1,null);
 try(var bones=new PrintWriter(new File(dir,"audit/bones.csv"))){
 bones.println("k,lock,joint,xCm,yCm,zCm,lengthCm");
 for(int i=0;i<4;i++){
 int g=i/2;anchor[i][0]=anchor[i][192]=anchor[i][96];
 for(int k=0;k<=192;k++){
 if(anchor[i][k]==0)throw new Error("missing "+k);
 double t=yaw[k],scale=169./930;int n=0;double X=0,Y=0,Z=0;
 for(var p:arcs[g]){double u=(i%2*2-1)*p[0],x=-scale*(u*cos(t)+p[2]*sin(t)),y=scale*(981-p[1]),z=scale*(p[2]*cos(t)-u*sin(t));
 bones.println(k+","+id(i)+","+n+","+x+","+y+","+z+","+(n==0?0:hypot(hypot(x-X,y-Y),z-Z)));X=x;Y=y;Z=z;n++;}}
 int h=g==0?135:315;var img=new BufferedImage(48,h,2);
 for(int y=0;y<h;y++)for(int x=0;x<48;x++){
 double v=y/(double)h,u=x/47.,yy=py(g,v);
 int px=(int)round(320+sample(g,yy,0)*(i%2*2-1)+(u-.5)*11);
 int c=im.getRGB(px,(int)round(yy));int r=c>>16&255,b=c&255;
 if((c>>>24)<128||b<r+6||r>139)c=0x403e58;
 double edge=min(u,1-u),strength=.80+.20*ramp(edge*10);
 int alpha=(int)(255*ramp(edge*18)*ramp((v-.02*pow(2*u-1,2))*60)*ramp((1-v)*9));
 img.setRGB(x,y,alpha<<24|(int)((c>>16&255)*strength)<<16|(int)((c>>8&255)*strength)<<8|(int)((c&255)*strength));}
 add("Inner60_R62_"+id(i),img,365,(int)(py(g,0)*3-90),rig(i,parent));}}
 log.close();m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R62.cmo3"),false))throw new IOException();System.exit(0);}
}
