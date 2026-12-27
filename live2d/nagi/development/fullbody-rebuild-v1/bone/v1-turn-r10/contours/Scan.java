package fresh;
import java.util.*;
import java.io.*;
import java.nio.file.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
public class Scan extends Audit {
 static boolean hair(int c){int r=c>>16&255;return r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static boolean skin(int c){int r=c>>16&255;return r>145&&r>(c&255)+20&&r>(c>>8&255)+10;}
 static int at(BufferedImage b,int x,int y){return b.getRGB(256+x,45+y);}
 static int[][] boxes={{-68,108,69,144},{-52,125,53,154},{-35,35,35,91},{-68,63,-24,122},{28,63,72,122},{-68,211,-34,272},{35,211,69,272},{-105,85,-65,190},{65,85,105,190}};
 static String[] keys={"face","jaw","bang","shortL","shortR","longL","longR","backL","backR"};
 static double edge(BufferedImage b,int k,int s){
  if(k==4){
   var widths=new ArrayList<Integer>();
   for(int y=215;y<=262;y++){
    int n=0;for(int i=35;i<=67;i++)if(hair(at(b,i*s,y)))n++;
    widths.add(n);
   }
   Collections.sort(widths);return widths.get(24);
  }
  int[] lo={117,135,215,100},hi={133,143,262,184};
  var list=new ArrayList<Integer>();
  for(int y=lo[k];y<=hi[k];y++){
   int start=k==2?35:112,step=k==2?1:-1;
   for(int i=start;i>=-36&&i<=(k==2?67:112);i+=step){
    int x=s*i,c=at(b,x,y);
    if(k<2?skin(c):hair(c)&&hair(at(b,x+s*step,y))){list.add(x);break;}
   }
  }
  if(list.size()<(hi[k]-lo[k]+1)/2)throw new IllegalStateException();
  Collections.sort(list);return list.get(list.size()/2);
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.ROOT);root=new File(args[0]);
  var dir=file("../../artwork/turn-v3");var refs=new HashMap<String,Ref>();
  for(String line:Files.readAllLines(new File(dir,"views.csv").toPath())){
   var r=line.split(",");if(r[6].equals("0"))refs.put(r[0],new Ref(dir,r));
  }
  File dest=file("contours");new File(dest,"frames").mkdirs();
  var cache=new HashMap<String,BufferedImage>();BufferedImage prev=null;
  try(var out=new PrintWriter(new File(dest,"scan.csv"))){
   out.print("total,seconds,id,offset");
   for(String key:keys)out.print(","+key+"Mismatch,"+key+"Step");
   for(String key:new String[]{"cheek","lower","inner","outer","width"})for(String side:new String[]{"L","R"})out.print(","+key+side+"Art,"+key+side+"Model");
   out.println();
   for(String line:Files.readAllLines(file("frames.csv").toPath()).subList(1,98)){
    String[] r=line.split(",");int t=Integer.parseInt(r[0]);String id=r[2];
    if(!cache.containsKey(id))cache.put(id,refs.get(id).read());
    var a=cache.get(id);var b=ImageIO.read(new File(args[1],"v"+t+".png"));
    var strip=page(720,312);
    for(int y=-8;y<304;y++)for(int x=-120;x<120;x++){
     int u=at(a,x,y),v=at(b,x,y);
     strip.setRGB(x+120,y+8,u);strip.setRGB(x+360,y+8,v);
     int gray=(((v>>16&255)+(v>>8&255)+(v&255))/6+105)*65793;
     strip.setRGB(x+600,y+8,hair(u)!=hair(v)?(hair(u)?0x0968c0:0xe6541a):skin(u)!=skin(v)?(skin(u)?0x008978:0xbc258b):gray);
    }
    ImageIO.write(strip,"png",new File(dest,"frames/"+t+".png"));
    out.print(String.join(",",Arrays.copyOf(r,4)));
    for(int k=0;k<boxes.length;k++){
     int[] p=boxes[k];int n=0,d=0,z=0;
     for(int x=p[0];x<p[2];x++)for(int y=p[1];y<p[3];y++){
      int u=at(a,x,y),v=at(b,x,y);n++;
      if(k<2?skin(u)!=skin(v):hair(u)!=hair(v))d++;
      if(prev!=null)z+=diff(v,at(prev,x,y));
     }
     out.printf(",%.3f,%s",100.*d/n,prev==null?"":String.format("%.3f",z/(3.*n)));
    }
    for(int k=0;k<5;k++)for(int s:new int[]{-1,1})out.printf(",%.0f,%.0f",edge(a,k,s),edge(b,k,s));
    out.println();prev=b;
   }
  }
 }
}
