package fresh;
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
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.cubism.doc.model.exporter.*;
class Rebuild61 {
 static CModelSource m;
 static double clamp(double x){return Math.max(0,Math.min(1,x));}
 static double bell(double x){return Math.exp(-x*x);}
 static void refine(CArtMeshSource a,boolean under){
 var ext=a.getTextureInputExtension();var old=ext.getModelImageInput();
 var src=old.getModelImage().getFilteredImage().getImage().getJBufferedImage();
 int w=src.getWidth(),h=src.getHeight();
 var im=new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
 int rgb=src.getRGB(x,y),alpha=rgb>>>24;
 if(x>1&&x<w-2&&y>1&&y<h-2){
 int sum=0,near=0;
 for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){
 int c=src.getRGB(x+i,y+j),v=c>>>24;
 sum+=v*(3-Math.abs(i))*(3-Math.abs(j));if(v>(near>>>24))near=c;
 }
 double avg=sum/81.;
 if(alpha<24&&avg>24)rgb=near;
 double gain=under?.68:.46;
 if(alpha>0||avg>24)alpha=(int)Math.round(alpha+gain*(avg-alpha));
 }
 im.setRGB(x,y,(alpha<<24)|(rgb&0xffffff));
 }
 var id=a.getId().toString()+"_61";var image=CModelImage.Companion.a(m,id,new CImageResource(im,false),id,new CModelImageGuid(UUID.randomUUID()));
 var mat=new CAffine(old.getOptionalTransformOnCanvas());ext.removeTextureInput(old);
 var input=new CTextureInput_ModelImage(ext,image);input.setOptionalTransformOnCanvas(mat);ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 }
 static void temple(CArtMeshSource a,File dir)throws Exception{
 var ext=a.getTextureInputExtension();var old=ext.getModelImageInput();
 var src=old.getModelImage().getFilteredImage().getImage().getJBufferedImage();
 var ref=ImageIO.read(new File(dir,"../v1-turn-r13/hair-art/N0146-plain.png"));
 int w=src.getWidth(),h=src.getHeight();
 System.out.println("PATCH "+w+" "+h);
 var im=new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);
 for(int y=2;y<h-2;y++)for(int x=2;x<w-2;x++){
 int p=src.getRGB(x,y);if((p>>>24)==0)continue;
 int u=433+x*92/w,v=200+y*171/h;
 // Stay within the original lock as it travels across the temple.
 boolean safe=true;
 for(int j=-2;j<=2;j++)for(int i=-7;i<=15;i++)if(!isHair(ref.getRGB(u+i,v+j)))safe=false;
 if(!safe||u>=480)continue;
 // Let the inner reinforcement narrow towards the ends. Keep the ear side clear.
 double feather=clamp((480-u)/9.)*clamp((u-442)/8.)*clamp((v-210)/23.)*clamp((333-v)/25.);
 int sum=0;
 for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++)sum+=src.getRGB(x+i,y+j)>>>24;
 int alpha=(int)Math.round(feather*(p>>>24)*clamp((sum/25.-36)/124.));
 im.setRGB(x,y,(alpha<<24)|(p&0xffffff));
 }
 var id=a.getId().toString()+"_61";var image=CModelImage.Companion.a(m,id,new CImageResource(im,false),id,new CModelImageGuid(UUID.randomUUID()));
 var mat=new CAffine(old.getOptionalTransformOnCanvas());ext.removeTextureInput(old);
 var input=new CTextureInput_ModelImage(ext,image);input.setOptionalTransformOnCanvas(mat);ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
 }
 static boolean isHair(int p){return (p>>>24)>120&&(p>>16&255)<132&&(p&255)>(p>>16&255)+9&&(p>>8&255)<135;}
 static void build(File dir)throws Exception{
 m=CModelSource.Companion.a(new File(dir,"../v1-turn-r60/NagiV1R60.cmo3"),false);
 try(var log=new PrintWriter(new File(dir,"changes.csv"))){
 log.println("mesh,opacityKeys");
 for(var a:m.getAllArtMeshes()){
 String id=a.getId().toString();
 if(id.equals("Detail51_R54_Short_L_32")){
 temple(a,dir);
 var times=a.getKeyformGridSource().getKeyformBindings().get(0).getKeys();
 for(int i=0;i<times.size();i++){
 int k=Math.round((times.get(i)-398)*2);
 if(k>=60&&k<=70){
 float q=switch(k){case 62->.54f;case 63,64,65,66->.94f;case 67->.66f;case 68->.16f;default->0f;};
 a.getKeyforms().get(i).setOpacity(q);
 System.out.println("PATCH key "+k+" "+q);
 }}
 log.println(id+",7");continue;
 }
 boolean back=id.matches("Under_(Side)?Back_[RL]");
 boolean edge=id.matches("Under_Edge_Hair_(Short|Temple|Long).*")&&!id.contains("Fork");
 boolean body=id.matches("Hair_(ShortRoot|ShortSide|LongRoot|LongSide)_[RL]");
 if(id.contains("LongSide"))continue;
 if(!(back||edge||body))continue;
 var bind=a.getKeyformGridSource().getKeyformBindings();
 if(bind.size()!=1||!bind.get(0).getParameterId().toString().equals("ParamBoneFrame"))throw new IOException(id);
 var keys=bind.get(0).getKeys();int n=0;
 if(keys.size()!=a.getKeyforms().size())throw new IOException(id);
 if(!back)refine(a,edge);
 for(int i=0;i<keys.size();i++){
 float f=keys.get(i);if(f<=398||f>=494||body)continue;
 var form=a.getKeyforms().get(i);double q=form.getOpacity();if(q<=0)continue;
 double k=(f-398)*2;
 if(back){
 double strength=clamp((k-100)/6.)*clamp((118-k)/6.);
 double power=id.contains("SideBack")?(id.endsWith("_L")?1.18:1.46):(id.endsWith("_L")?1.10:.92);
 q=Math.pow(q,1+(power-1)*strength);
 }
 else if(id.contains("Long")){

 q*=1+4.6*clamp((k-14)/12.)*clamp((178-k)/12.);
 }else{
 double focus=bell((k-67)/13.)+.48*bell((k-131)/17.);
 double amount=id.contains("ShortRoot")?.04:id.contains("ShortEar")?.06:.085;
 q*=1+(.02+amount*focus)/.11;
 }
 form.setOpacity((float)clamp(q));n++;
 }
 log.println(id+","+n);
 }}
 m.setup();m.createModelInstance(RenderType.NORMAL);
 if(!m.saveModel(new File(dir,"NagiV1R61.cmo3"),false))throw new IOException();
 }
 public static void main(String[] args){try{build(new File(args[0]));System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
