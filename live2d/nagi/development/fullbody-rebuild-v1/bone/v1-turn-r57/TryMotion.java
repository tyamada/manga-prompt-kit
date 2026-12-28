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
public class TryMotion {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
 static void build()throws Exception{
  var m=CModelSource.Companion.a(file("../v1-turn-r56/NagiV1R56.cmo3"),false);
    try(var log=new PrintWriter(System.getProperty("mode","pair")+"-id.csv")){
   for(var mesh:m.getAllArtMeshes()){
    var id=mesh.getId().toString();
    boolean bangs=id.matches("RestHair_26[2-7]|(Under_Edge_|Tip_)?Hair_Bang.*|Detail51_R54_Bang.*");
    boolean longs=id.matches("RestHair_23[23]|(Under_Edge_|Tip_)?Hair_Long.*");
    boolean shorts=id.matches("RestHair_25[89]|RestHair_26[01]|(Under_Edge_|Tip_)?Hair_(Short|Temple).*|Detail51_R54_Short.*");
    boolean hide="bang57".equals(System.getProperty("mode"))?!bangs:"long57".equals(System.getProperty("mode"))?!longs:!shorts;
        if("solo".equals(System.getProperty("mode")))hide=!(bangs||id.matches("Hair_V14_Bangs.*|Under_(TempleBang|BangBridge).*|Fringe48_.*|Part40_Front.*|Detail51_R53_Bang.*"));
    if("side".equals(System.getProperty("mode")))hide=!(shorts||id.matches("Hair_V14_Short.*|Under_(ShortReverse|TurnTemple).*|Detail51_R53_ShortSide_.*"));
    log.println(id+","+hide);
    if(hide)for(var form:mesh.getKeyforms())form.setOpacity(0);
   }
  }
  var model=m.createModelInstance(RenderType.NORMAL);
  var ps=model.getParameterSet();Motion.load(root.toPath().resolve("../v1-turn-r56"));
 var out=new PrintWriter(new File(root,"trials.csv"));out.println("frame,delta,toggle,alphaReversal,step");
 for(int f:new int[]{67,78,7,16,41,65,84,88,94}){
 int[][] a=new int[7][];
 for(int i=0;i<7;i++){var im=ImageIO.read(new File(System.getProperty("prior"),"short56"+(2*f+i-3)+".png"));a[i]=im.getRGB(0,0,780,1344,null,0,780);}
 for(int delta:new int[]{0,-8,-4,4,8,-12}){
 if(delta!=0)for(int i=2;i<=4;i++){
 float t=398+f+(i-3)*.5f;final float diff=delta*.01f*(i==3?1f:.5f);
 ps.setValue(new CParameterId("ParamBoneFrame"),t);
 Motion.apply(t,(id,v)->ps.setValue(new CParameterId(id),v+(id.matches("ParamLockShort(Ear|Side)_R")?diff:0)));
 var im=m.getRenderedImage(1536,3072,ps,new CColor(0,0,0,0),u->kotlin.Unit.INSTANCE);
 a[i]=im.getJBufferedImage().getRGB(378,90,780,1344,null,0,780);}
 int hits=0,rev=0,step=0;
 for(int i=1;i<=5;i++)for(int j=0;j<a[i].length;j++){
 int x=a[i-1][j]>>>24,y=a[i][j]>>>24,z=a[i+1][j]>>>24;
 if((x<128)!=(y<128)&&(y<128)!=(z<128))hits++;
 rev+=Math.abs(x-y)+Math.abs(y-z)-Math.abs(x-z);step+=Math.abs(y-z);}
 out.println(f+","+delta+","+hits+","+rev+","+step);out.flush();
 }}
 out.close();
 }}
