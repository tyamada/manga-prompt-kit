import java.io.*;
import javax.imageio.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import java.util.*;
class Read{
 static BufferedImage register(String n)throws Exception{
 if(n.equals("front"))return ImageIO.read(new File("../front-v1/idle.png"));
 var grid=new ArrayList<double[]>();String src="";
 for(String line:Files.readAllLines(Path.of("grid.csv"))){
 String[] f=line.split(",");if(!n.equals(f[0]))continue;
 src=f[1];grid.add(Arrays.stream(f,2,6).mapToDouble(Double::parseDouble).toArray());}
 var atlas=ImageIO.read(new File(src+".png"));
 var im=new BufferedImage(992,1586,BufferedImage.TYPE_INT_ARGB);
 var h=im.createGraphics();h.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 int k=1;
 for(int y=60;y<1550;y++){
 if(y>grid.get(k)[1]&&k<grid.size()-1)k++;
 var a=grid.get(k-1);var b=grid.get(k);
 double t=(y-a[1])/(b[1]-a[1]),s=a[3]+t*(b[3]-a[3]),c=a[2]+t*(b[2]-a[2]),v=a[0]+t*(b[0]-a[0]);
  var l=grid.get(Math.max(0,k-2));var r=grid.get(Math.min(grid.size()-1,k+1));
 for(int z=0;z<4;z++){
 if(z==1)continue;
 double span=b[1]-a[1],m=(b[z]-l[z])/(b[1]-l[1]),q=(r[z]-a[z])/(r[1]-a[1]);
 double u=a[z]+(b[z]-a[z])*t*t*(3-2*t)+span*t*(1-t)*((1-t)*m-t*q);
 if(z==0)v=u;if(z==2)c=u;if(z==3)s=u;
 }
 if(v<0||v>=atlas.getHeight())continue;
 h.setClip(251,y,490,1);
 h.drawImage(atlas,new java.awt.geom.AffineTransform(s,0,0,1,496-c*s,y-v),null);
 }
 h.dispose();ImageIO.write(im,"png",new File("art/"+n+".png"));return im;
 }
 static int val(String s){return (int)Math.round(Double.parseDouble(s));}
 static boolean limb(String s){return s.matches("(Shoulder|Elbow|Wrist|Palm|MiddleTip|Hip|Knee|Ankle|Heel|Ball|Toe)\\..");}
 public static void main(String[] args)throws Exception{
 for(String prefix:new String[]{""}){var sheet=new BufferedImage(1600,640,1);var g=sheet.createGraphics();g.setColor(Color.WHITE);g.fillRect(0,0,1600,640);
 var rows=Files.readAllLines(Path.of(prefix.isEmpty()?"projection.csv":"trial.csv"));
 var log=new PrintWriter(prefix+"coverage.csv","UTF-8");log.println("view,end,outside_samples,total_samples");
 int i=0;
 for(String n:"front right45 right90 right135 back left135 left90 left45".split(" ")){
 var im=register(n);
 var out=new BufferedImage(992,1586,1);var h=out.createGraphics();
 h.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
 h.setColor(new Color(0xf2f5fa));h.fillRect(0,0,992,1586);h.drawImage(im,0,0,null);
 var map=new LinkedHashMap<String,String[]>();
 for(var row:rows)if(row.startsWith(n+",")){var r=row.split(",");map.put(r[1],r);}
 h.setColor(new Color(0x162e49));h.setFont(new Font("SansSerif",1,24));h.drawString("NAGI    /    169 cm    /    "+prefix+n,36,44);
 h.setFont(new Font("SansSerif",0,17));h.drawString("R   blue     L   pink     +   artwork     o   3D",536,44);
 for(int pass=0;pass<2;pass++)for(var r:map.values()){
 int x=val(r[3]),y=val(r[4]);String key=r[1];boolean main=limb(key)||!key.contains(".");
 if(pass==0){
 if(r[2].isEmpty())continue;
 var p=map.get(r[2]);int u=val(p[3]),v=val(p[4]);
 int m=Math.max(1,(int)Math.ceil(Math.hypot(x-u,y-v))),bad=0;
 for(int a=0;a<=m;a++)if(im.getRGB(Math.round(x+(u-x)*a/(float)m),Math.round(y+(v-y)*a/(float)m))>=0)bad++;
 log.println(n+","+key+","+bad+","+(m+1));
 h.setStroke(new BasicStroke(main?7:4));h.setColor(Color.WHITE);h.drawLine(x,y,u,v);
 h.setStroke(new BasicStroke(main?4:2));h.setColor(new Color(key.endsWith(".L")?0xc30054:key.endsWith(".R")?0x004eb3:0x00614a));h.drawLine(x,y,u,v);
 }else{
 if(!r[5].isEmpty()){
 int u=val(r[5]),v=val(r[6]);h.setColor(new Color(0x653608));h.setStroke(new BasicStroke(2));h.drawLine(x,y,u,v);
 h.setStroke(new BasicStroke(6));h.drawLine(u-7,v,u+7,v);h.drawLine(u,v-7,u,v+7);
 h.setColor(Color.ORANGE);h.setStroke(new BasicStroke(3));h.drawLine(u-7,v,u+7,v);h.drawLine(u,v-7,u,v+7);}
 int d=main?6:3;h.setColor(Color.WHITE);h.fillOval(x-d,y-d,d*2,d*2);h.setColor(Color.BLACK);h.setStroke(new BasicStroke(2));h.drawOval(x-d,y-d,d*2,d*2);
 }}
 ImageIO.write(out,"png",new File(prefix+n+".png"));
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 g.drawImage(out,200*i,0,200*i+200,640,246,55,746,1586,null);i++;
 }
 log.close();ImageIO.write(sheet,"png",new File(prefix+"overview.png"));}
 }}
