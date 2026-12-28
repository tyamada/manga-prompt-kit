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

import com.live2d.cubism.doc.model.parts.CPartSource;
class Curve59 extends Audit {
 static File root;static CModelSource m;static CPartSource face;
 static PrintWriter split;
 static BufferedImage img(CArtMeshSource a){return a.getTextureInputExtension().getModelImageInput().getModelImage().getFilteredImage().getImage().getJBufferedImage();}
 static void put(CArtMeshSource a,BufferedImage im,CAffine mat){
 var id=a.getId().toString()+"_59";var image=CModelImage.Companion.a(m,id,new CImageResource(im,false),id,new CModelImageGuid(UUID.randomUUID()));
 var ext=a.getTextureInputExtension();
 if(mat==null){var old=ext.getModelImageInput();mat=new CAffine(old.getOptionalTransformOnCanvas());mat.scale(.25,.25);ext.removeTextureInput(old);}
 var input=new CTextureInput_ModelImage(ext,image);input.setOptionalTransformOnCanvas(mat);ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 }
 // Piecewise cubic Bezier, parameterised by longitudinal position in the source.
 // Columns are longitudinal station, then three or five guide hairs, in source pixels.
 static double[][] ear={
 {0,2.07,2.5,2.93},{4,2.06,2.49,2.93},{8,1.86,2.86,3.86},
 {12,1.32,2.96,4.62},{16,1.28,3,4.72},{18,1.28,3,4.72},
 {22,1.21,2.51,3.80},{24.5,1.2023,2.445,3.6877},{25.6,1.21,2.505,3.80},
 {27.5,1.28,3,4.72},{31,1.28,3,4.72},{33,.64,2.67,4.67},
 {34.4,.35,2.5,4.65},{36.7,.23,1.67,3.11},{39,.23,1.64,3.05},
 {41,.225,1.61,2.995},{44,.15,1.06,1.98},{46.25,.075,.535,.995},{47,.35,.35,.35}};
 static double[][] side={
 {0,5.37,5.71,6.12,6.5,6.87},{1,3.7,4.45,5.26,6.06,6.75},
 {3,.84,2.15,3.69,5.08,6.53},{5,.49,1.95,3.50,4.94,6.51},
 {9,.49,1.91,3.43,4.99,6.51},{11,.68,2.13,3.55,5.06,6.50},
 {13,1.52,2.71,4,5.27,6.38},{15.7,2.28,3.11,4.04,4.94,5.72},
 {23,2.28,3.12,4,4.91,5.72},{30,2.28,3.15,4.01,4.89,5.72},
 {36,2.25,3.00,3.85,4.64,5.37},{41,2.21,2.86,3.52,4.23,4.84},
 {48,2.21,2.83,3.49,4.19,4.79},{52,2.185,2.73,3.33,3.92,4.465},
 {55,2.13,2.50,2.91,3.33,3.70},{56,2.084,2.34,2.60,2.88,3.116},
 {57,2.26,2.26,2.26,2.26,2.26}};
 static double edge(double[][] q,double y,int which){
 int n=q[0].length-1;
 double g=eval(q,y,which==1?1:n),axis=eval(q,y,(n+1)/2);
 return max(0,min(q==ear?5:7,axis+(g-axis)/.86));
 }
 static double dye(double[][] q,double y,double x,double l,double r){
 int n=q[0].length-1;
 double prev=l,base=0;
 for(int i=1;i<=n+1;i++){
 double next=i<=n?eval(q,y,i):r, mark=i<=n?.07+.86*(i-1)/(n-1):1;
 if(next<prev-1e-6)throw new IllegalStateException("inverted guides "+y);
 if(x<=next)return base+(mark-base)*max(0,min(1,(x-prev)/max(1e-8,next-prev)));
 prev=next;base=mark;
 }
 return 1;
 }
 static void record()throws Exception{
 try(var f=new PrintWriter(new File(root,"guides.csv"))){
 f.println("bundle,station,leftEdge,outerLeft,innerLeft,axis,innerRight,outerRight,rightEdge");
 for(var q:List.of(ear,side)){
 int n=q[0].length-1;
 for(int j=0;j<=q[q.length-1][0]*4;j++){
 double y=j/4.;
 f.printf(Locale.ROOT,"%s,%.2f,%.6f,",n==3?"ear":"cheek",y,edge(q,y,1));
 for(int i=1;i<=n;i++){
 f.printf(Locale.ROOT,"%.6f,",eval(q,y,i));
 if(n==3&&i<=2)f.print(",");
 }
 f.printf(Locale.ROOT,"%.6f%n",edge(q,y,2));
 }}}
 }
 static double slope(double[][] q,int i,int j){
 if(i==0||i==q.length-1)return 0;
 double a=(q[i][j]-q[i-1][j])/(q[i][0]-q[i-1][0]),b=(q[i+1][j]-q[i][j])/(q[i+1][0]-q[i][0]);
 return a*b<=0?0:2*a*b/(a+b);}
 static double eval(double[][] q,double y,int j){
 int i=0;while(i+2<q.length&&y>q[i+1][0])i++;
 double h=q[i+1][0]-q[i][0],s=min(1,max(0,(y-q[i][0])/h)),r=1-s;
 double a=q[i][j],b=q[i+1][j];
 return r*r*r*a+3*r*r*s*(a+h*slope(q,i,j)/3)+3*r*s*s*(b-h*slope(q,i+1,j)/3)+s*s*s*b;
 }
 static void build()throws Exception{
 record();m=CModelSource.Companion.a(new File(root,"../v1-turn-r57/NagiV1R57.cmo3"),false);
 try(var o=new PrintWriter(new File(root,"profiles.csv"))){
 o.println("mesh,station,left,center,right,width");
 for(var a:m.getAllArtMeshes()){
 String id=a.getId().toString();if(!id.matches("(Tip_)?Hair_Short(Ear|Side)_L"))continue;
 boolean e=id.contains("Ear"),tip=id.startsWith("Tip_");var q=e?ear:side;
 int offset=0;
 var src=img(a);int w=src.getWidth(),h=src.getHeight();
 System.out.println("source "+id+" "+w+" "+h);
 if(h==(e?19:37)&&tip)offset=e?28:20;if(w!=(e?5:7)||h+offset!=(e?47:57))throw new IOException("unexpected atlas");
 var dst=new BufferedImage(w*4,h*4,2);
 for(int y=0;y<4*h;y++){
 double z=offset+(y+.5)/4,l=edge(q,z,1),r=edge(q,z,2);
 o.printf(Locale.ROOT,"%s,%.4f,%.5f,%.5f,%.5f,%.5f%n",id,z,l,eval(q,z,e?2:3),r,r-l);
 int iy=y/4,lo=0,hi=w-1;
 int peak=0;for(int xx=0;xx<w;xx++)peak=max(peak,src.getRGB(xx,iy)>>>24);if(peak==0)continue;
 while(lo<hi&&(src.getRGB(lo,iy)>>>24)<128)lo++;
 while(hi>lo&&(src.getRGB(hi,iy)>>>24)<128)hi--;
 for(int x=0;x<4*w;x++){
 double coverage=0;
 for(int j=0;j<8;j++){double t=offset+(y+(j+.5)/8)/4;
 coverage+=max(0,min(x+1,4*edge(q,t,2))-max(x,4*edge(q,t,1)))/8;}
 if(coverage<=0)continue;
 double u=max(lo,min(hi,lo-.5+dye(q,z,(x+.5)/4,l,r)*(hi-lo+1)));
 int ix=(int)u,c=src.getRGB(ix,iy),b=src.getRGB(min(ix+1,hi),iy),v=((int)round(peak*coverage))<<24;
 for(int k:new int[]{0,8,16})v|=(int)round((c>>k&255)*(1-u+ix)+(b>>k&255)*(u-ix))<<k;
 dst.setRGB(x,y,v);
 }}
 put(a,dst,null);
 }}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(root,"NagiV1R59.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{root=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
