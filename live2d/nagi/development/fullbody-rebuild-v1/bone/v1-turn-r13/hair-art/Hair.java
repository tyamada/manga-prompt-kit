import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;
public class Hair{
 static BufferedImage b;
 static double cx,top,s;
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static void draw(Graphics2D g,int x,int y,double scale){
  var old=g.getTransform();g.translate(x,y);g.scale(scale/s,scale/s);g.translate(-cx,-top);g.drawImage(b,0,0,null);g.setTransform(old);
 }
 static void read(String[] row)throws Exception{
  Path path=Path.of("../../../artwork/turn-v3",row[7]);
  if(!row[8].equals(HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(Files.readAllBytes(path)))))throw new IOException(row[0]);
  b=ImageIO.read(path.toFile());cx=Double.parseDouble(row[9]);top=Double.parseDouble(row[10]);s=Double.parseDouble(row[11]);
 }
 static PrintWriter out;
 static Graphics2D g;
 static String id;
 static int color(int x,int y){return x<0||x>=b.getWidth()||y<0||y>=b.getHeight()?0:b.getRGB(x,y);}
 static boolean core(int c){return (c>>>24)>=128&&(c>>16&255)<=61&&(c&255)>(c>>16&255)+7;}
 static double med(ArrayList<Double> l){Collections.sort(l);return l.size()==0?Double.NaN:(l.get(l.size()/2)+l.get((l.size()-1)/2))/2;}
 static int px(double x){return 390+(int)Math.round(3*x);}
 static int py(double y){return (int)Math.round(3*y);}
 static void sample(String label,int y,int l,int r,int side,int tx,int ty,Color c){
  var left=new ArrayList<Double>();var right=new ArrayList<Double>();var thick=new ArrayList<Double>();var shade=new ArrayList<Double>();
  int count=0;
  for(int j=(int)Math.ceil(top+s*(y-2.5)-.5);j<top+s*(y+2.5)-.5;j++){
   count++;
   int lo=(int)Math.round(cx+s*l),hi=(int)Math.round(cx+s*r)-1;
   int start=lo,end=hi;
   while(start<=hi&&!hair(color(start,j)))start++;
   while(end>=lo&&!hair(color(end,j)))end--;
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
  boolean merged=(label.startsWith("short")&&ty==0);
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
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);
  var refs=new HashMap<String,String[]>();
  for(String line:Files.readAllLines(Path.of("../../../artwork/turn-v3/views.csv"))){var row=line.split(",");if(row[6].equals("0"))refs.put(row[0],row);}
  int n=0;
  var marks=Files.readAllLines(Path.of("marks.txt"));
  out=new PrintWriter("measure.csv");
  out.println("id,part,y,edge,x,width,ink,shade,tipX,tipY,inkRows,rows");
  for(String line:Files.readAllLines(Path.of("../frames.csv")).subList(1,97)){
   var fr=line.split(",");if(!fr[3].equals("0"))continue;
   read(refs.get(fr[2]));

   id=fr[2];
   String[] mark=marks.get(n++).split(" ");if(!id.equals("N"+mark[0]))throw new IOException(id);
   var v=Arrays.stream(mark).mapToInt(Integer::parseInt).toArray();
   var panel=new BufferedImage(780,933,1);g=panel.createGraphics();
   g.setColor(new Color(242,246,250));g.fillRect(0,0,780,933);
   g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
   draw(g,390,0,3);
   ImageIO.write(panel,"png",new File(id+"-plain.png"));
   var shortC=new Color(255,155,23);
   sample("front",84,v[1]-1,v[2]+1,1,v[3],v[4],Color.CYAN);
   sample("shortL",105,v[5]==0?v[6]-9:v[5]-1,v[6]+2,1,v[7],v[5]==0?0:v[8],shortC);
   sample("shortR",105,v[9]-2,v[10]==0?v[9]+9:v[10]+1,-1,v[11],v[10]==0?0:v[12],shortC);
   for(int sign:new int[]{-1,1}){
    String side=sign<0?"L":"R";
    for(int y:new int[]{225,240,255})sample("long"+side,y,sign<0?-65:33,sign<0?-30:67,-sign,0,0,new Color(35,237,140));
    for(int y:new int[]{260,275,290})sample("back"+side,y,sign<0?-128:88,sign<0?-88:128,sign,0,0,new Color(252,104,178));
    sample("mantle"+side,165,sign<0?-100:15,sign<0?-15:100,sign,0,0,new Color(219,178,255));
   }
   g.dispose();ImageIO.write(panel,"png",new File(id+".png"));
  }
  out.close();
 }
}
