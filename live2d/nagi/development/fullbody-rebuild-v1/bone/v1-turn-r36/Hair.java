package fresh;
import com.live2d.sdk.cubism.core.*;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;
public class Hair {
 static double scale=3718./930;
 static double x(float u){return 2048*u/scale;}
 static double y(float v){return (-2048*v+2048-3900)/scale+930;}
 record Pixel(int a,int b,int c,double u,double v){
  double at(float[] p,int axis){return p[a+axis]*(1-u-v)+p[b+axis]*u+p[c+axis]*v;}
 }
 static BufferedImage b;
 static double cx,top,s;
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static PrintWriter out;
 static Graphics2D g;
 static String id;
 static int color(int x,int y){return x<0||x>=b.getWidth()||y<0||y>=b.getHeight()?0:b.getRGB(x,y);}
 static boolean core(int c){return (c>>>24)>=128&&(c>>16&255)<=61&&(c&255)>(c>>16&255)+7;}
 static double med(ArrayList<Double> l){Collections.sort(l);return l.size()==0?Double.NaN:(l.get(l.size()/2)+l.get((l.size()-1)/2))/2;}
 static int px(double x){return 390+(int)Math.round(3*x);}
 static int py(double y){return (int)Math.round(3*y);}
 static void sample(String label,int y,int l,int r,int side,double tx,double ty,Color c){
  var left=new ArrayList<Double>();var right=new ArrayList<Double>();var thick=new ArrayList<Double>();var shade=new ArrayList<Double>();
  int count=0;
  for(int j=(int)Math.ceil(top+s*(y-2.5)-.5);j<top+s*(y+2.5)-.5;j++){
   count++;
   int lo=(int)Math.round(cx+s*l),hi=(int)Math.round(cx+s*r)-1;
   int start=lo,end=hi;
   while(start<=hi&&!hair(color(start,j)))start++;
   while(end>=lo&&!hair(color(end,j)))end--;
   if(label.equals("front")||label.startsWith("short")){
    int mid=(lo+hi)/2;
    if(!hair(color(mid,j)))for(int k=1;k<=(hi-lo)/2;k++){
     if(hair(color(mid+k,j))){mid+=k;break;}
     if(hair(color(mid-k,j))){mid-=k;break;}
    }
    start=end=mid;
    while(start>lo&&hair(color(start-1,j)))start--;
    while(end<hi&&hair(color(end+1,j)))end++;
   }
   if(label.startsWith("long")){
    int best=0,head=start,tail=start;
    for(int p=start;p<=end;p++){
     if(!hair(color(p,j)))continue;
     if(p-tail>1+.8*s)head=p;
     tail=p;
     if(p-head+1>best){best=p-head+1;start=head;}
    }
    end=start+best-1;
    if(best<9*s)continue;
   }
   if(end-start+1<s*2)continue;
   double a=(start-cx)/s,z=(end+1-cx)/s;
   left.add(a);right.add(z);
   int i=side<0?start:end,d=-side;
   double darkness=0;
   for(int m=0;m<s*2;m++){
    int rgb=color(i+m*d,j);
    if(hair(rgb))darkness+=Math.min(1,Math.max(0,(72-(rgb>>16&255))/36.))*Math.min(1,2*s-m)/s;
   }
   shade.add(darkness);
   int k=0;
   while(k<=.95*s&&!core(color(i+k*d,j)))k++;
   if(k>.95*s)continue;
   int m=0;
   while(m<=s*2.6&&core(color(i+(k+m)*d,j)))m++;
   if(m>2.6*s)continue;
   thick.add(m/s);
  }
  double a=med(left),z=med(right),edge=side<0?a:z;
  boolean merged=label.startsWith("short")&&(side>0?a<=l+.4:z>=r-.4);
  g.setColor(c);g.setStroke(new BasicStroke(2));
  if(Double.isFinite(edge)){
   if(!merged)g.drawLine(px(a),py(y),px(z),py(y));
   g.fillOval(px(edge)-4,py(y)-4,9,9);
  }
  if(ty>0)g.drawOval(px(tx)-6,py(ty)-6,12,12);
  out.print(id+","+label+","+y);
  for(double v:new double[]{edge,merged?Double.NaN:(a+z)/2,merged?Double.NaN:z-a,thick.size()>=count*.25?med(thick):Double.NaN,med(shade),ty>0?tx:Double.NaN,ty>0?ty:Double.NaN})
    out.print(Double.isFinite(v)?String.format(",%.3f",v):",");
  out.println(","+thick.size()+","+count);
 }
 record Mark(CubismDrawableView d, Pixel px){
  double x(){return Hair.x((float)px.at(d.getVertexPositions(),0));}
  double y(){return Hair.y((float)px.at(d.getVertexPositions(),1));}
 }
 static java.util.function.Function<String,CubismDrawableView> tipMesh;static Mark mark(CubismDrawableView d,double xx,double yy){return mark(d,tipMesh.apply(d.getId()),xx,yy);}static Mark mark(CubismDrawableView d,CubismDrawableView other,double xx,double yy){
  var p=d.getVertexPositions();var ix=d.getIndices();Pixel best=null;double min=1e8;
  for(int h=0;h<ix.length;h+=3){
   int a=ix[h]*2,b=ix[h+1]*2,c=ix[h+2]*2;
   double X=x(p[a]),Y=y(p[a+1]),q=xx-X,r=yy-Y;
   double bx=x(p[b])-X,by=y(p[b+1])-Y,cxx=x(p[c])-X,cy=y(p[c+1])-Y,det=bx*cy-by*cxx;
   if(Math.abs(det)<1e-6)continue;
   double u=(q*cy-r*cxx)/det,v=(bx*r-by*q)/det;
   double err=Math.max(0,-u)+Math.max(0,-v)+Math.max(0,u+v-1);
   if(err<min){min=err;best=new Pixel(a,b,c,u,v);}
  }
  if(other!=null){var alt=mark(other,null,xx,yy);var px=alt.px();if(Math.max(0,-px.u)+Math.max(0,-px.v)+Math.max(0,px.u+px.v-1)<min)return alt;}return new Mark(d,best);
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);Path d=Path.of(args[0]);
  s=3718./1240;cx=390;top=3*(975-930*3718./3720)-137;
  boolean old=args.length>1&&args[1].equals("35");
  String rev=old?"35":"36";
  var model=CubismMoc.instantiate(Files.readAllBytes(d.resolve((old?"../v1-turn-r35/":"")+"viewer/Nagi.moc3"))).instantiateModel();
  var param=model.findParameterView("ParamBoneFrame");param.setValue(398);model.update();
  tipMesh=name->old?null:model.findDrawableView("Tip_"+name);var front=model.findDrawableView("Hair_BangLong_C");
  var center=mark(front,4.5,84);var tip=mark(front,-7,103);
  var l=mark(model.findDrawableView("Hair_ShortSide_R"),-41,105);
  var r=mark(model.findDrawableView("Hair_ShortSide_L"),45,105);
  var lt=mark(model.findDrawableView("Hair_Temple_R"),-26,121);
  var rt=mark(model.findDrawableView("Hair_Temple_L"),32,121);
  out=new PrintWriter(d.resolve("hair"+rev+".csv").toFile());
  out.println("frame,part,y,edge,x,width,ink,shade,tipX,tipY,inkRows,rows");
  for(int i=0;i<97;i++){
   id=""+i;param.setValue(398+i);model.update();
   b=ImageIO.read(new File((old?"ZoomOld":"Zoom")+"Hair"+(398+i)+".png"));
   var panel=new BufferedImage(780,933,1);g=panel.createGraphics();g.setColor(new Color(242,246,250));g.fillRect(0,0,780,933);g.drawImage(b,0,0,null);
   int a=(int)Math.round(center.x()),u=(int)Math.round(l.x()),v=(int)Math.round(r.x());
   sample("front",84,a-13,a+13,1,tip.x(),tip.y(),Color.CYAN);
   sample("shortL",105,u-12,u+13,1,lt.x(),lt.y(),Color.ORANGE);
   sample("shortR",105,v-11,v+10,-1,rt.x(),rt.y(),Color.ORANGE);
   for(int sign:new int[]{-1,1}){
    String side=sign<0?"L":"R";
    for(int y:new int[]{225,240,255})sample("long"+side,y,sign<0?-65:32,sign<0?-30:67,-sign,0,0,new Color(35,237,140));
    for(int y:new int[]{260,275,290})sample("back"+side,y,sign<0?-128:88,sign<0?-88:128,sign,0,0,new Color(252,104,178));
    sample("mantle"+side,165,sign<0?-100:15,sign<0?-15:100,sign,0,0,new Color(219,178,255));
   }
   g.dispose();
  }
  out.close();
 }
}
