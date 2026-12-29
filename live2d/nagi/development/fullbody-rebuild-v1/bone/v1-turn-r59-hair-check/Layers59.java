package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
class Layers59{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var model=dir.resolve("../v1-turn-r59");var m=Probe.load(model);Motion.load(model);
 var pic=new BufferedImage(1500,1212,1);var g=pic.createGraphics();
 g.setColor(new Color(0xe5edf5));g.fillRect(0,0,1500,1212);g.setFont(new Font("Meiryo",1,19));
 var ids=new HashMap<String,String>();
 String[] names={"bangs","short","long","back"},files={"bang59","short59","long59","back"};
 for(String group:names)for(String row:Files.readAllLines(dir.resolve("../v1-turn-r59-hair/"+group+"-id.csv")))if(row.endsWith(",false"))ids.put(row.split(",")[0],group);
 try(var f=new PrintWriter(dir.resolve("audit.csv").toFile());var p=new PrintWriter(dir.resolve("layers.csv").toFile())){
 f.println("k,sec,group,alphaArea,opaque128,upper220,lower400,centerBack,previousDelta");
 p.println("k,group,id,opacity,minX,minY,maxX,maxY");
 int[][] prev=new int[4][];int col=0;
 for(int k=0;k<193;k++){
 float t=398+k*.5f;Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();
 for(var v:m.getDrawableViews()){
 String id=v.getId();if(!ids.containsKey(id)||v.getOpacity()<=0)continue;
 float[] xy=v.getVertexPositions();float l=9999,r=-9999,u=9999,b=-9999;
 for(int i=0;i<xy.length;i+=2){float x=390+xy[i]*1536,y=1446-xy[i+1]*1536;l=Math.min(x,l);r=Math.max(x,r);u=Math.min(y,u);b=Math.max(y,b);}
 p.printf(Locale.ROOT,"%d,%s,%s,%.5f,%.1f,%.1f,%.1f,%.1f%n",k,ids.get(id),id,v.getOpacity(),l,u,r,b);
 }
 boolean show=k==0||k==2||k==46||k==96||k==138||k==192;
 for(int j=0;j<4;j++){
 var im=ImageIO.read(new File(files[j]+k+".png"));int[] a=im.getRGB(0,0,780,1344,null,0,780);long sum=0,delta=0;int area=0,upper=0,lower=0,center=0;
 for(int i=0;i<a.length;i++){
 int v=a[i]>>>24;sum+=v;if(k>0)delta+=Math.abs(v-(prev[j][i]>>>24));
 if(v>=128){area++;if(i<220*780)upper++;if(i>=400*780)lower++;if(i%780>=350&&i%780<430&&i/780>=500&&i/780<950)center++;}
 }
 f.printf(Locale.ROOT,"%d,%.4f,%s,%.2f,%d,%d,%d,%d,%.2f%n",k,k/60.,names[j],sum/255.,area,upper,lower,center,delta/255.);prev[j]=a;
 if(show){
 int x=250*col,y=new int[]{48,251,455,785}[j],l=new int[]{140,130,146,0}[j],u=new int[]{65,125,310,0}[j],w=780-2*l,h=new int[]{374,380,630,1344}[j];
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 g.drawImage(im,x+4,y,x+246,y+242*h/w,l,u,l+w,u+h,null);
 g.setColor(Color.WHITE);g.drawRect(x,y,249,242*h/w+2);
 }}
 if(show){g.setColor(new Color(0x162336));g.fillRect(250*col,0,250,46);g.setColor(Color.WHITE);g.drawString(String.format(Locale.ROOT,"%.3f s",k/60.),250*col+71,31);col++;}
 }
 }g.dispose();ImageIO.write(pic,"png",dir.resolve("compare.png").toFile());
 }}
