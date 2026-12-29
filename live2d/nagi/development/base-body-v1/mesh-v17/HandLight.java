import javax.imageio.ImageIO;
import java.io.*;
import java.nio.file.*;
class HandLight {
 static Process clip(String path)throws IOException {
  return new ProcessBuilder("ffmpeg","-v","error","-i",path,"-frames:v","105","-f","rawvideo","-pix_fmt","bgr24","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 }
 public static void main(String[] args)throws Exception {
  var versions=new Process[]{clip("../mesh-v16/preview.mp4"),clip("preview.mp4")};
  byte[][] pixels=new byte[2][592*794*3];

  double[][] previous=new double[3][120*130];
  for(var p:previous)java.util.Arrays.fill(p,-1);
  int index=-1;
  try(var out=new PrintWriter("hand-light.csv")){
   out.println("from,to,fromWrist,toWrist,commonPixels,artStep,v16Step,v17Step,error16,error17");
    for(String line:Files.readAllLines(Path.of(args[0],"tracks.txt"))){
    String[] r=line.split(" ");
    int f=Integer.parseInt(r[2]);
    if(!r[1].equals("explain")||f>22)continue;
    while(index<Integer.parseInt(r[0])){
     for(int i=0;i<2;i++)new DataInputStream(versions[i].getInputStream()).readFully(pixels[i]);
     index++;
    }
    var art=ImageIO.read(new File(String.format("../motion-v5/art/explain-%03d-front.png",f)));
    double x=Double.parseDouble(r[4]),y=Double.parseDouble(r[5]),t=Double.parseDouble(r[6]);

    for(int start:new int[]{20,60}){
     int end=start==20?60:126;
     double[] step=new double[3];
     int count=0;
     for(int k=start;k<end;k++)for(int j=-60;j<60;j++){
      int a=(int)(x+Math.cos(t)*k-Math.sin(t)*j),b=(int)(y+Math.sin(t)*k+Math.cos(t)*j);
      int n=k*120+j+60,h=(b/2*592+a/2)*3;
      int rgb=art.getRGB(a,b);
      boolean all=true;
      double[] delta=new double[3];
      for(int i=0;i<3;i++){
       boolean ref=i==0;
       byte[] p=pixels[Math.max(0,i-1)];
       int red=ref?(rgb>>16)&255:p[h+2]&255,green=ref?(rgb>>8)&255:p[h+1]&255,blue=ref?rgb&255:p[h]&255;
       double y0=(ref?(rgb>>>24)>127:blue<230)?(77*red+150*green+29*blue)/256.0:-1;
       if(y0<0||previous[i][n]<0)all=false;
       delta[i]=Math.abs(y0-previous[i][n]);previous[i][n]=y0;
      }
      if(all){count++;for(int i=0;i<3;i++)step[i]+=delta[i];}
     }
     if(count>0)out.printf(java.util.Locale.ROOT,"%d,%d,%d,%d,%d,%.3f,%.3f,%.3f,%.3f,%.3f%n",f-1,f,start,end-1,count,step[0]/count,step[1]/count,step[2]/count,Math.abs(step[1]-step[0])/count,Math.abs(step[2]-step[0])/count);
    }
   }
  }
  for(var p:versions)if(p.waitFor()!=0)throw new IOException();
 }
}
