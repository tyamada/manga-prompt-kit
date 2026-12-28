import javax.imageio.ImageIO;
import java.io.*;
class Bounds{
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter(new File(args[0],"coverage.csv"))){
 out.println("group,k,sec,minX,minY,maxX,maxY,visible");
 for(int k=0;k<=192;k++)for(String group:new String[]{"short59","long59","bang59","back"}){
 File f=new File(group+k+".png");
 for(int j=0;j<150&&!f.exists();j++)Thread.sleep(1000);
 Thread.sleep(80);
 var im=ImageIO.read(f);int w=im.getWidth(),h=im.getHeight(),l=w,r=0,t=h,b=0,v=0;
 int[] p=im.getRGB(0,0,w,h,null,0,w);
 for(int i=0;i<p.length;i++)if((p[i]>>>24)>2){int x=i%w,y=i/w;l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);v++;}
 if(v==0)throw new IOException(f.toString());out.printf("%s,%d,%.3f,%d,%d,%d,%d,%d%n",group,k,k/60.,l,t,r,b,v);out.flush();
 }
 }}}
