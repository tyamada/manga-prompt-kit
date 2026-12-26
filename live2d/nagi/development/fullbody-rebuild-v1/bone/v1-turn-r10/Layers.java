package fresh;
import com.live2d.sdk.cubism.core.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
public class Layers {
 static int H=640,W=480;
 static int[] owner=new int[W*H];
 static BufferedImage texture;
 static String[] names=new String[400];
 static class Stat{
  int n,x0=9999,x1,y0=9999,y1; double sx,sy;
  void add(int x,int y){n++;sx+=x;sy+=y;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);}
  String csv(){return n==0?"0,,,,":String.format(Locale.ROOT,"%.2f,%.2f,%.2f,%.1f,%.1f",n*.25,(sx/n+.5)/2-120,(sy/n+.5)/2,(x1+1-x0)*.5,(y1+1-y0)*.5);}
 }
 static Stat paint(CubismDrawableView d){
  var p=d.getVertexPositions();var uv=d.getVertexUvs();var ix=d.getIndices();int id=d.getIndex()+1;
  var s=new Stat();
  for(int i=0;i<ix.length;i+=3){
   int a=2*ix[i],b=2*ix[i+1],c=2*ix[i+2];
   double ax=240+1024*p[a],ay=933-1024*p[a+1],bx=1024*(p[b]-p[a]),by=-1024*(p[b+1]-p[a+1]),cx=1024*(p[c]-p[a]),cy=-1024*(p[c+1]-p[a+1]),det=bx*cy-by*cx;
   for(int y=Math.max(0,(int)(ay+Math.min(0,Math.min(by,cy))));y<H&&y<=ay+Math.max(0,Math.max(by,cy));y++)
   for(int x=Math.max(0,(int)(ax+Math.min(0,Math.min(bx,cx))));x<W&&x<=ax+Math.max(0,Math.max(bx,cx));x++){
    double u=((x+.5-ax)*cy-(y+.5-ay)*cx)/det,v=(bx*(y+.5-ay)-by*(x+.5-ax))/det;
    if(u<0||v<0||u+v>1)continue;
    int tx=(int)(texture.getWidth()*(uv[a]+u*(uv[b]-uv[a])+v*(uv[c]-uv[a]))),ty=(int)(texture.getHeight()*(1-uv[a+1]-u*(uv[b+1]-uv[a+1])-v*(uv[c+1]-uv[a+1])));
    if((texture.getRGB(tx,ty)>>>24)*d.getOpacity()<100)continue;
    if(owner[y*W+x]!=id)s.add(x,y);owner[y*W+x]=id;
   }
  }return s;
 }
 static int color(String n){
  if(n==null)return 0xf1f4fa;
  if(n.matches(".*(LongSide).*"))return 0x1ba899;
  if(n.matches(".*(ShortSide|Temple).*"))return 0xe77245;
  if(n.matches(".*(Back|Wisp).*"))return 0x364567;
  if(n.contains("Bang")||n.contains("Crown"))return 0x9676d7;
  if(n.contains("Neck")||n.contains("ChinShadow"))return 0xf3c14a;
  if(n.matches("Face|Chin|.*Face.*|Under_Profile|Ear_."))return 0xffe3cf;
  if(n.startsWith("Brow"))return 0xc12666;
  return 0x77808d;
 }
 public static void main(String[] args)throws Exception{
  Path dir=Path.of(args[0]),base=dir.resolve("viewer");
  var moc=CubismMoc.instantiate(Files.readAllBytes(base.resolve("Nagi.moc3")));
  var model=moc.instantiateModel();var param=model.findParameterView("ParamBoneFrame");
  texture=ImageIO.read(base.resolve("atlas.png").toFile());
  var ds=model.getDrawableViews().clone();
  try(var out=new PrintWriter(dir.resolve("layers.csv").toFile());var band=new PrintWriter(dir.resolve("neck.csv").toFile())){
   out.println("total,id,order,area,x,y,width,height,visibleArea,vx,vy,vwidth,vheight");
   band.println("total,id,countInNeckBox");
   for(int t=398;t<=494;t++){
    param.setValue(t);model.update();Arrays.sort(ds,Comparator.comparingInt(d->d.getDrawOrder()));
    Arrays.fill(owner,0);Map<Integer,Stat> raw=new TreeMap<>(),visible=new TreeMap<>();Map<String,Integer> box=new TreeMap<>();
    for(var d:ds)if(d.getOpacity()>.39){
     int id=d.getIndex()+1;names[id]=d.getId();var st=paint(d);
     if(st.n>0){raw.put(id,st);visible.put(id,new Stat());}
    }
    int[] palette=new int[names.length];for(int h=0;h<names.length;h++)palette[h]=color(names[h]);var im=new BufferedImage(W,H,1);
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
     int k=owner[y*W+x];
     if(k!=0){
      visible.get(k).add(x,y);
      if(x>=214&&x<278&&y>=294&&y<326)box.merge(names[k],1,Integer::sum);
     }
     im.setRGB(x,y,palette[k]);
    }
    for(var d:ds){int id=d.getIndex()+1;if(raw.containsKey(id))out.println(t+","+names[id]+","+d.getDrawOrder()+","+raw.get(id).csv()+","+visible.get(id).csv());}
    for(var e:box.entrySet())band.println(t+","+e.getKey()+","+e.getValue());
    ImageIO.write(im,"png",new File("mask"+t+".png"));
   }
  }
  System.out.println("PASS 97");System.exit(0);
 }
}
