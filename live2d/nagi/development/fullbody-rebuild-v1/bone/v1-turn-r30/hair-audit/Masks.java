package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import java.awt.image.*;
import com.live2d.sdk.cubism.core.*;
public class Masks{
 static final int W=960,H=1260;
 static int[] top=new int[W*H],skin=top.clone(),ink=top.clone(),below=top.clone();
 static BufferedImage tex;static String[] lastHair=new String[W*H], underBrow=lastHair.clone();
 static void paint(CubismDrawableView d){
  String name=d.getId();
  boolean base=name.startsWith("Hair_");
  if(idle&&name.startsWith("RestHair_"))return;
  double opacity=idle&&base?1:d.getOpacity();
  if(opacity<.5)return;
  int owner=names.indexOf(name.replace("Under_Edge_",""))+1;
  if(owner==0&&name.matches("Under_(Back|SideBack|TempleBang|ShortReverse|BangBridge|LongBehindEar|SideSleeve|WispSleeve|TurnCap).*"))owner=41;  float[] xy=d.getVertexPositions(),uv=d.getVertexUvs();
  short[] ix=d.getIndices();
  double[] p=new double[xy.length];
  for(int k=0;k<p.length;k++)p[k]=k%2==0?480+xy[k]*2048*3*930/3718.:(2048-xy[k]*2048-3900)*3*930/3718.+2790;
  for(int k=0;k<ix.length;k+=3){
   int a=2*ix[k],b=2*ix[k+1],c=2*ix[k+2];
   double x=p[a],y=p[a+1],u=p[b]-x,v=p[b+1]-y,l=p[c]-x,m=p[c+1]-y,det=u*m-l*v;
   int i0=Math.max(0,(int)Math.min(x,Math.min(p[b],p[c]))),i1=Math.min(W,(int)Math.max(x,Math.max(p[b],p[c]))+1);
   int j0=Math.max(0,(int)Math.min(y,Math.min(p[b+1],p[c+1]))),j1=Math.min(H,(int)Math.max(y,Math.max(p[b+1],p[c+1]))+1);
   for(int j=j0;j<j1;j++)for(int i=i0;i<i1;i++){
    double r=i+.5-x,s=j+.5-y,t=(r*m-s*l)/det,z=(s*u-r*v)/det,w=1-t-z;
    if(t<0||z<0||w<0)continue;
    int tx=(int)((uv[a]*w+uv[b]*t+uv[c]*z)*2048),ty=(int)((1-uv[a+1]*w-uv[b+1]*t-uv[c+1]*z)*2048);
    int col=tex.getRGB(tx,ty);if((col>>>24)*opacity<128)continue;
    int at=j*W+i;top[at]=owner;skin[at]=owner>0&&!base?1:0;
   }
  }
 }
 static boolean idle;
 static List<String> names=new ArrayList<>();
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]),root=dir.resolve(".."),art=dir.resolve("../../../artwork/turn-v3");
 for(String r:Files.readAllLines(root.resolve("pivots.csv")))if(r.startsWith("Hair_"))names.add(r.split(",")[0]);
 if(names.size()!=40)throw new AssertionError();
 names.add("Shared");Files.write(dir.resolve("parts.txt"),names);
 tex=ImageIO.read(root.resolve("viewer/atlas.png").toFile());
 var model=CubismMoc.instantiate(Files.readAllBytes(root.resolve("viewer/Nagi.moc3"))).instantiateModel();
 var ds=model.getDrawableViews().clone();
 for(String line:Files.readAllLines(art.resolve("views.csv"))){
 var r=line.split(",");if(!r[6].equals("0"))continue;
 int t=Integer.parseInt(r[3]);if(!Files.readAllLines(root.resolve("frames.csv")).stream().anyMatch(z->z.startsWith(t+",")&&z.endsWith(",0")))continue;
 var src=ImageIO.read(art.resolve(r[7]).normalize().toFile());
 var im=new BufferedImage(W,H,1);var g=im.createGraphics();
 g.setColor(new java.awt.Color(242,246,250));g.fillRect(0,0,W,H);
 g.setRenderingHint(java.awt.RenderingHints.KEY_INTERPOLATION,java.awt.RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 double s=3/Double.parseDouble(r[11]);g.translate(480,0);g.scale(s,s);g.translate(-Double.parseDouble(r[9]),-Double.parseDouble(r[10]));g.drawImage(src,0,0,null);g.dispose();
 ImageIO.write(im,"png",new File("art"+t+".png"));
 model.findParameterView("ParamBoneFrame").setValue(t);model.update();idle=t==398||t==494;
 Arrays.sort(ds,Comparator.comparingInt(CubismDrawableView::getDrawOrder).thenComparingInt(CubismDrawableView::getIndex));
 Arrays.fill(top,0);for(var d:ds)paint(d);
 var mask=new BufferedImage(W,H,BufferedImage.TYPE_BYTE_GRAY);byte[] b=((java.awt.image.DataBufferByte)mask.getRaster().getDataBuffer()).getData();
 for(int k=0;k<b.length;k++)b[k]=(byte)(top[k]+skin[k]*64);
 ImageIO.write(mask,"png",dir.resolve("mask/"+(t-398)+".png").toFile());
 }
 }
}
