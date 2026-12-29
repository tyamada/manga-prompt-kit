package fresh;
import com.live2d.sdk.cubism.core.*;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Shape {static int[] tex;static int W0=4096;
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
 if(near.isEmpty())continue;pts.add(near.get(0));
 double center=near.get(near.size()/2).x;
 pts.add(near.stream().min(Comparator.comparingDouble(w->hypot(w.y-h,w.x-center))).get());pts.add(near.get(near.size()-1));
 }
 return pts;
 }
 static double[] profile(List<Point> list,float[] p){
 double[] out=new double[list.size()*2];int j=0;
 for(var pt:list){out[j++]=pt.pos(p,0);out[j++]=pt.pos(p,1);}
 return out;}
 static double dist(double[] p,int i,int j){return hypot(p[i]-p[j],p[i+1]-p[j+1]);}
 static double[] join(double[] a,double[] b){var c=Arrays.copyOf(a,a.length+b.length);System.arraycopy(b,0,c,a.length,b.length);return c;}
 static void measure(PrintWriter log,String id,double[][] a,double[][] b,double[] opacity){
 for(int k=0;k<=192;k++){
 double[] p=a[k],q=b[k];double arc=0,width=0,step=0,accel=0;
 for(int i=0;i<p.length;i+=6){
 width+=dist(p,i,i+4);
 if(i>0&&i!=q.length)arc+=dist(p,i-4,i+2);
 for(int j=i;j<=i+4;j+=4){
 double x=p[j]-p[2],y=p[j+1]-p[3];
 if(k>0){
 double u=a[k-1][j]-a[k-1][2],v=a[k-1][j+1]-a[k-1][3];
 step+=pow(x-u,2)+pow(y-v,2);
 if(k<192)accel+=pow(a[k+1][j]-a[k+1][2]+u-2*x,2)+pow(a[k+1][j+1]-a[k+1][3]+v-2*y,2);
 }}}
 log.printf(Locale.ROOT,"%s,%d,%.3f,%.3f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f%n",id,k,k/60.,opacity[k],arc,width*6/p.length,p[p.length-4],p[p.length-3],sqrt(step*3/p.length),sqrt(accel*3/p.length));
 }}
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]);Motion.load(dir);
 Path prior=dir.resolve("../v1-turn-r57");
 tex=ImageIO.read(prior.resolve("viewer/atlas.png").toFile()).getRGB(0,0,W0,W0,null,0,W0);
 Map<String,List<Point>> tracks=new LinkedHashMap<>();
 for(int rev=57;rev<=58;rev++){
 Motion.load(rev==57?prior:dir);var m=Probe.load(rev==57?prior:dir);
 Map<String,double[][]> paths=new LinkedHashMap<>(),bases=new LinkedHashMap<>();
 Map<String,double[]> levels=new LinkedHashMap<>();
 for(var d:m.getDrawableViews())if(d.getId().matches("Hair_(Bang|Short|Temple|Long).*")){
 String id=d.getId();paths.put(id,new double[193][]);bases.put(id,new double[193][]);levels.put(id,new double[193]);}
 for(int k=0;k<=192;k++){
 float f=398+.5f*k;Motion.apply(f,(key,val)->m.findParameterView(key).setValue(val));m.findParameterView("ParamBoneFrame").setValue(f);m.update();
 for(String id:paths.keySet()){
 var body=m.findDrawableView(id);var tip=m.findDrawableView("Tip_"+id);
 var a=profile(tracks.computeIfAbsent(id,u->track(body)),body.getVertexPositions());
 var b=profile(tracks.computeIfAbsent("Tip_"+id,u->track(tip)),tip.getVertexPositions());
 paths.get(id)[k]=join(a,b);bases.get(id)[k]=a;levels.get(id)[k]=body.getOpacity();
 }}
 try(var log=new PrintWriter(dir.resolve("tracks"+rev+".csv").toFile())){
 log.println("mesh,k,seconds,bodyAlpha,length,width,tipX,tipY,step,accel");
 for(String id:paths.keySet())measure(log,id,paths.get(id),bases.get(id),levels.get(id));
 }}}
}
