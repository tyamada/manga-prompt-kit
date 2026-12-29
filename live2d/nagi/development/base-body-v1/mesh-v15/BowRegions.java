import java.io.*;
import java.util.*;
class BowRegions {
 static Process open(String p)throws Exception{
  return new ProcessBuilder("ffmpeg","-v","error","-i",p,"-vf","select=between(n\\,167\\,247),crop=192:92:792:176","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 }
 public static void main(String[] args)throws Exception{
  var videos=List.of(open("../mesh-v14/inspection.mp4"),open("inspection.mp4"));
  byte[] data=new byte[192*92*3];
  try(var out=new PrintWriter("bow-zones.csv")){
   out.println("bowFrame,leftV14,centerV14,rightV14,leftV15,centerV15,rightV15");
   for(int f=0;f<81;f++){
    out.print(f);
    for(var p:videos){
     if(p.getInputStream().readNBytes(data,0,data.length)!=data.length)throw new IOException();
     int[] counts=new int[3];
     for(int i=0;i<data.length;i+=3){
      int y=i/3%192,r=data[i]&255,g=data[i+1]&255,b=data[i+2]&255;
      if(b>187&&b-g>65&&b-r>115)counts[y<50?0:y<142?1:2]++;
     }
     for(int n:counts)out.print(","+n);
    }
    out.println();
   }
  }
  for(var p:videos)if(p.waitFor()!=0)throw new IOException();
 }
}
