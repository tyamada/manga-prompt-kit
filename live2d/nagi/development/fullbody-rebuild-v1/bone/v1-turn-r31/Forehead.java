package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import java.awt.image.*;
import com.live2d.sdk.cubism.core.*;
public class Forehead{
 static final int W=540,H=174;
 static int[] top=new int[W*H],skin=top.clone(),ink=top.clone(),below=top.clone();
 static BufferedImage tex;static String[] lastHair=new String[W*H], underBrow=lastHair.clone();
 static void paint(CubismDrawableView d){
  String name=d.getId();
  if(d.getOpacity()<.5)return;
  name=name.replace("BrowInk_","Brow_");int brow=name.equals("Brow_R")?1:name.equals("Brow_L")?2:0;
  boolean hair=name.equals("Under_TurnCap")||name.contains("Hair_")||name.contains("ShortReverse")||name.contains("BangBridge");
  float[] xy=d.getVertexPositions(),uv=d.getVertexUvs();
  short[] ix=d.getIndices();
  double[] p=new double[xy.length];
  for(int k=0;k<p.length;k++)p[k]=k%2==0?270+xy[k]*2048*3*930/3718.:(2048-xy[k]*2048-3900)*3*930/3718.+2790-96;
  for(int k=0;k<ix.length;k+=3){
   int a=2*ix[k],b=2*ix[k+1],c=2*ix[k+2];
   double x=p[a],y=p[a+1],u=p[b]-x,v=p[b+1]-y,l=p[c]-x,m=p[c+1]-y,det=u*m-l*v;
   int i0=Math.max(0,(int)Math.min(x,Math.min(p[b],p[c]))),i1=Math.min(W,(int)Math.max(x,Math.max(p[b],p[c]))+1);
   int j0=Math.max(0,(int)Math.min(y,Math.min(p[b+1],p[c+1]))),j1=Math.min(H,(int)Math.max(y,Math.max(p[b+1],p[c+1]))+1);
   for(int j=j0;j<j1;j++)for(int i=i0;i<i1;i++){
    double r=i+.5-x,s=j+.5-y,t=(r*m-s*l)/det,z=(s*u-r*v)/det,w=1-t-z;
    if(t<0||z<0||w<0)continue;
    int tx=(int)((uv[a]*w+uv[b]*t+uv[c]*z)*2048),ty=(int)((1-uv[a+1]*w-uv[b+1]*t-uv[c+1]*z)*2048);
    int col=tex.getRGB(tx,ty);if((col>>>24)*d.getOpacity()<128)continue;
    int at=j*W+i;
    if(brow>0){
     if((col>>16&255)>135&&(col>>16&255)>(col&255)){skin[at]=brow;below[at]=top[at];underBrow[at]=lastHair[at];}
     else ink[at]=brow;
    }
    lastHair[at]=name;top[at]=brow>0?brow:hair?3:4;
   }
  }
 }

 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]);
 var rows=Files.readAllLines(dir.resolve("frames.csv"));
 try(var out=new PrintWriter(dir.resolve("forehead.csv").toFile())){
 out.println("frame,offset,version,y,side,layer,x,artX");
 for(int ver:new int[]{30,31}){
 var root=ver==30?dir.resolve("../v1-turn-r30"):dir;
 tex=ImageIO.read(root.resolve("viewer/atlas.png").toFile());
 var model=CubismMoc.instantiate(Files.readAllBytes(root.resolve("viewer/Nagi.moc3"))).instantiateModel();
 var ds=model.getDrawableViews().clone();
 for(int i=0;i<=96;i++){
 var f=rows.get(i+1).split(",");
 var art=ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile());
 model.findParameterView("ParamBoneFrame").setValue(i+398);model.update();
 Arrays.fill(lastHair,null);
 Arrays.sort(ds,Comparator.comparingInt(a->a.getDrawOrder()));
 for(var d:ds)paint(d);
 for(int y=32;y<90;y++)for(int sign:new int[]{-1,1}){
 int x=269,a=269;
 while(x>0&&lastHair[(3*y-96)*W+270+sign*x]==null)x--;
 while(a>0&&!Hair.hair(art.getRGB(390+sign*a,3*y)))a--;
 out.printf(Locale.ROOT,"%d,%s,%d,%d,%s,%s,%.3f,%.3f%n",i,f[3],ver,y,sign<0?"L":"R",lastHair[(3*y-96)*W+270+sign*x],x/3.,a/3.);
 }
 }
 }
 }
 }
}
