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
class Curve58 extends Audit {
 static File root;static CModelSource m;static CPartSource face;
 static PrintWriter split;
 static BufferedImage img(CArtMeshSource a){return a.getTextureInputExtension().getModelImageInput().getModelImage().getFilteredImage().getImage().getJBufferedImage();}
 static void put(CArtMeshSource a,BufferedImage im,CAffine mat){
 var id=a.getId().toString()+"_58";var image=CModelImage.Companion.a(m,id,new CImageResource(im,false),id,new CModelImageGuid(UUID.randomUUID()));
 var ext=a.getTextureInputExtension();
 if(mat==null){var old=ext.getModelImageInput();mat=new CAffine(old.getOptionalTransformOnCanvas());mat.scale(.25,.25);ext.removeTextureInput(old);}
 var input=new CTextureInput_ModelImage(ext,image);input.setOptionalTransformOnCanvas(mat);ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 }
 // Piecewise cubic Bezier, parameterised by longitudinal position in the source.
 static double[][] ear={{0,2,3},{4,2,3},{8,1.85,4},{12,1,4.92},{18,1,5},{22,1,4.01},{24.5,1,3.89},{25.6,1,4.01},{27,1,5},{31,1,5},{33,.23,5},{34.95,0,5},{36,0,3.52},{38,0,3.27},{41,0,3.26},{44,0,2.05},{46.25,0,1.05},{47,.35,.35}};
 static double[][] side={{0,5.25,7},{1,3.55,7},{3,.32,7},{5,0,7},{10,0,7},{13,1.10,6.9},{15,2,6},{23,2,6},{31,2,6},{36,2,5.63},{40,2,5.08},{49,2,5},{52,2,4.65},{55,2,3.83},{56,2,3.25},{57,2.26,2.26}};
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
 m=CModelSource.Companion.a(new File(root,"../v1-turn-r57/NagiV1R57.cmo3"),false);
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
 double z=offset+(y+.5)/4,l=eval(q,z,1),r=eval(q,z,2);
 o.printf(Locale.ROOT,"%s,%.4f,%.5f,%.5f,%.5f,%.5f%n",id,z,l,(l+r)/2,r,r-l);
 int iy=y/4,lo=0,hi=w-1;
 int peak=0;for(int xx=0;xx<w;xx++)peak=max(peak,src.getRGB(xx,iy)>>>24);if(peak==0)continue;
 while(lo<hi&&(src.getRGB(lo,iy)>>>24)<128)lo++;
 while(hi>lo&&(src.getRGB(hi,iy)>>>24)<128)hi--;
 for(int x=0;x<4*w;x++){
 double coverage=0;
 for(int j=0;j<8;j++){double t=offset+(y+(j+.5)/8)/4;
 coverage+=max(0,min(x+1,4*eval(q,t,2))-max(x,4*eval(q,t,1)))/8;}
 if(coverage<=0)continue;
 double u=max(lo,min(hi,lo-.5+((x+.5)/4-l)/max(.0001,r-l)*(hi-lo+1)));
 int ix=(int)u,c=src.getRGB(ix,iy),b=src.getRGB(min(ix+1,hi),iy),v=((int)round(peak*coverage))<<24;
 for(int k:new int[]{0,8,16})v|=(int)round((c>>k&255)*(1-u+ix)+(b>>k&255)*(u-ix))<<k;
 dst.setRGB(x,y,v);
 }}
 put(a,dst,null);
 }}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(root,"NagiV1R58.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{root=new File(args[0]);build();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
