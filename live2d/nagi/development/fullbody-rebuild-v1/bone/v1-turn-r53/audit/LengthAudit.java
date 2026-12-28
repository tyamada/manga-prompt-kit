package fresh;
import com.live2d.sdk.cubism.core.*;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import javax.imageio.*;
import static java.lang.Math.*;
class LengthAudit extends Baseline {
 record Point(int a,int b,int c,double q,double r,double x,double y){
 double pos(float[] p,int axis){return (p[a+axis]+q*(p[b+axis]-p[a+axis])+r*(p[c+axis]-p[a+axis]))*(axis==0?1536:-1536)+(axis==0?390:1399);}
 }
 static List<Point> track(CubismDrawableView d){
 var p=d.getVertexPositions();var uv=d.getVertexUvs();var idx=d.getIndices();
 var samples=new ArrayList<Point>();
 for(int i=0;i<idx.length;i+=3){
 int a=2*idx[i],b=2*idx[i+1],c=2*idx[i+2];
 double X=390+p[a]*1536,Y=1399-p[a+1]*1536;
 double u=(p[b]-p[a])*1536,v=(p[a+1]-p[b+1])*1536,s=(p[c]-p[a])*1536,t=(p[a+1]-p[c+1])*1536,det=u*t-v*s;
 if(abs(det)<1e-7)continue;
 for(double y=ceil(Y+min(0,min(v,t)))+.5;y<=Y+max(0,max(v,t));y++)
 for(double x=ceil(X+min(0,min(u,s)))+.5;x<=X+max(0,max(u,s));x++){
 double q=((x-X)*t-(y-Y)*s)/det,r=(u*(y-Y)-v*(x-X))/det;
 if(q<0||r<0||q+r>1)continue;
 int xx=(int)(W0*(uv[a]+q*(uv[b]-uv[a])+r*(uv[c]-uv[a]))),yy=(int)(W0*(uv[a+1]+q*(uv[b+1]-uv[a+1])+r*(uv[c+1]-uv[a+1])));
 int color=tex[(4095-yy)*W0+xx];if((color>>>24)>80)samples.add(new Point(a,b,c,q,r,x,y));
 }}
 samples.sort(Comparator.comparingDouble(Point::y));var pts=new ArrayList<Point>();
 double low=samples.get(0).y,high=samples.get(samples.size()-1).y;
 for(int i=0;i<=16;i++){
 double h=low+(high-low)*i/16;
 var near=samples.stream().filter(w->abs(w.y-h)<=max(2,(high-low)/32)).sorted(Comparator.comparingDouble(Point::x)).toList();
 if(near.isEmpty())continue;
 double center=near.get(near.size()/2).x;
 pts.add(near.stream().min(Comparator.comparingDouble(w->hypot(w.y-h,w.x-center))).get());
 }
 return pts;
 }
 static double length(List<Point> pts,float[] p,int k){double sum=0;var a=pts.get(0);for(var b:pts){sum+=hypot(a.pos(p,0)-b.pos(p,0),a.pos(p,1)-b.pos(p,1));a=b;}return sum;}
 static int bottom(BitSet b){return b.isEmpty()?-1:(b.length()-1)/W;}
 static int span(BitSet b){return b.isEmpty()?0:(b.length()-1)/W-b.nextSetBit(0)/W+1;}
 public static void main(String[]args)throws Exception{
 var dir=Path.of(args[0]);var out=dir.resolve("audit");var m=Probe.load(dir);Motion.load(dir);
 tex=ImageIO.read(dir.resolve("viewer/atlas.png").toFile()).getRGB(0,0,W0,W0,null,0,W0);
 var groups=new LinkedHashMap<String,List<CubismDrawableView>>();var tracks=new HashMap<String,List<Point>>();
 for(var line:Files.readAllLines(dir.resolve("rig.csv")).subList(1,213)){var f=line.split(",");if(f[0].matches("(Tip_)?Hair_(Bang|Short|Temple).*|Fringe48_.*"))groups.computeIfAbsent(f[2].substring(9),z->new ArrayList<>()).add(m.findDrawableView(f[0]));}
 try(var o=new PrintWriter(out.resolve("length.csv").toFile());var z=new PrintWriter(out.resolve("layers.csv").toFile())){
 o.println("half,seconds,lock,length,chord,rootX,rootY,tipX,tipY,maskHeight,hairHeight,artHeight,pixels,bottomLive,bottomArt,shapeXor");
 z.println("half,lock,mesh,opacity,height,arc,firstX,firstY,lastX,lastY");
 var rows=Files.readAllLines(dir.resolve("../v1-turn-r52/overall.csv"));
 for(int k=0;k<=192;k++){
 Motion.apply(398+k*.5f,(key,val)->m.findParameterView(key).setValue(val));m.findParameterView("ParamBoneFrame").setValue(398+k*.5f);m.update();
 var live=read(new File(file(k).replace("mid52","mid53")));var art=read(dir.resolve("../v1-turn-r13/hair-art/"+rows.get(k+1).split(",")[1]+"-plain.png").toFile());
 for(var e:groups.entrySet()){
 BitSet b=new BitSet();String name=e.getKey();o.print(k+","+k/60.+","+name);
 var d=e.getValue().get(0);if(k==0&&!d.getId().startsWith("Fringe"))for(var part:e.getValue())tracks.put(part.getId(),track(part));
 if(d.getId().startsWith("Hair_")){
 var pts=tracks.computeIfAbsent(d.getId(),w->track(d));var p=d.getVertexPositions();var a=pts.get(0);var h=pts.get(pts.size()-1);
 double x=a.pos(p,0),y=a.pos(p,1),u=h.pos(p,0),v=h.pos(p,1);
 o.print(","+length(pts,p,k)+","+hypot(u-x,v-y)+","+x+","+y+","+u+","+v);
 }else o.print(",,,,,,");
 for(var mesh:e.getValue())if(mesh.getOpacity()>=.01){var s=new BitSet();mask(mesh,s);b.or(s);z.print(k+","+name+","+mesh.getId()+","+mesh.getOpacity()+","+span(s));
 if(mesh.getId().startsWith("Fringe"))z.println(",,,,,");
 else{
 var path=tracks.computeIfAbsent(mesh.getId(),w->track(mesh));
 var coords=mesh.getVertexPositions();var first=path.get(0);var end=path.get(path.size()-1);
 z.println(","+length(path,coords,k)+","+first.pos(coords,0)+","+first.pos(coords,1)+","+end.pos(coords,0)+","+end.pos(coords,1));
 }}
 var l=new BitSet();var a=new BitSet();
 for(int j=b.nextSetBit(0);j>=0;j=b.nextSetBit(j+1)){if(hair(live[j]))l.set(j);if(hair(art[j]))a.set(j);}
 var xor=(BitSet)l.clone();xor.xor(a);
 o.println(","+span(b)+","+span(l)+","+span(a)+","+b.cardinality()+","+bottom(l)+","+bottom(a)+","+(b.isEmpty()?"":xor.cardinality()/(double)b.cardinality()));
 }
 }
 }}
}
