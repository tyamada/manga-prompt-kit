import javax.imageio.ImageIO;
import java.io.*;
import java.nio.file.*;
class HandWidth {
 static Process clip(String path)throws IOException {
  return new ProcessBuilder("ffmpeg","-v","error","-i",path,"-frames:v","105","-f","rawvideo","-pix_fmt","bgr24","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 }
 public static void main(String[] args)throws Exception {
  var versions=new Process[]{clip("../mesh-v16/preview.mp4"),clip("preview.mp4")};
  byte[][] pixels=new byte[2][592*794*3];
  int index=-1;
  try(var out=new PrintWriter("hand-width.csv")){
   out.println("frame,fromWrist,refSpan,refFilled,v16Span,v16Filled,v17Span,v17Filled");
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
    for(int k=20;k<=100;k+=10){
     out.print(f+","+k);
     for(int i=-1;i<2;i++){
      int lo=99,hi=-99,n=0;
      for(int j=-50;j<50;j++){
       int a=(int)(x+Math.cos(t)*k-Math.sin(t)*j),b=(int)(y+Math.sin(t)*k+Math.cos(t)*j);
       if(i<0?(art.getRGB(a,b)>>>24)>127:(pixels[i][(b/2*592+a/2)*3]&255)<230){
        lo=Math.min(lo,j);hi=j;n++;
       }
      }
      out.print(","+Math.max(0,hi-lo+1)+","+n);
     }
     out.println();
    }
   }
  }
  for(var p:versions)if(p.waitFor()!=0)throw new IOException();
 }
}
