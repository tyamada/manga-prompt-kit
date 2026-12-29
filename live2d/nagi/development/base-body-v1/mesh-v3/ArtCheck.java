import javax.imageio.ImageIO;
import java.io.*;
import java.nio.file.*;
import java.awt.image.*;
import java.util.*;
class ArtCheck{
 static Process video(String p)throws Exception{return new ProcessBuilder("ffmpeg","-v","error","-i",p,"-pix_fmt","rgb24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();}
 public static void main(String[]args)throws Exception{
 var old=video("../mesh-v2/preview.mp4");var now=video("preview.mp4");
 var clips=List.of(old,now);int n=0;
 byte[][] data=new byte[2][592*794*3];
 try(var log=new PrintWriter("art.csv")){
 log.println("motion,frame,silhouetteV2,silhouetteV3,meanColorDeltaV2,meanColorDeltaV3");
 for(String row:Files.readAllLines(Path.of("frames.csv")).subList(2,513)){
 String[] a=row.split(",");int f=Integer.parseInt(a[1]);
 for(int i=0;i<2;i++)if(clips.get(i).getInputStream().readNBytes(data[i],0,data[i].length)!=data[i].length)throw new IOException();
 var path=Path.of(String.format("../motion-v5/art/%s-%03d-front.png",a[0],f));
 if(!Files.exists(path))continue;
 BufferedImage ref=ImageIO.read(path.toFile());n++;
 int[] gap={0,0};long[] diff={0,0};int area=0;
 for(int y=0;y<793;y++)for(int x=0;x<592;x++){
 int rgba=ref.getRGB(2*x+1,2*y+1),alpha=rgba>>>24;
 int index=(592*y+x)*3;
 for(int k=0;k<2;k++){
 int dark=0;
 for(int c=0;c<3;c++){
 int value=data[k][index+c]&255;dark=Math.max(dark,255-value);
 if(alpha>=128)diff[k]+=Math.abs(value-(255-(255-((rgba>>(16-8*c))&255))*alpha/255));
 }
 if((dark>22)!=(alpha>=128))gap[k]++;
 }
 if(alpha>=128)area++;
 }
 log.printf(Locale.ROOT,"%s,%d,%d,%d,%.4f,%.4f%n",a[0],f,gap[0],gap[1],diff[0]/(3.*area),diff[1]/(3.*area));
 }
 }
 for(var p:clips)if(p.waitFor()!=0)throw new Error();
 System.out.println("reference frames "+n);
 }
}
