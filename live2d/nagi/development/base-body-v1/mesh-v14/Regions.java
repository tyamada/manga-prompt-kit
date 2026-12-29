import java.io.*;
import java.util.*;
class Regions {
 static Process open(String p)throws Exception{
  return new ProcessBuilder("ffmpeg","-v","error","-i",p,"-vf","select=between(n\\,351\\,447),crop=144:120:816:60","-fps_mode","passthrough","-pix_fmt","rgb24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 }
 public static void main(String[] args)throws Exception{
  var videos=List.of(open("../mesh-v13/inspection.mp4"),open("inspection.mp4"));
  byte[] data=new byte[144*120*3];
  try(var out=new PrintWriter("face-zones.csv")){
   out.println("turnFrame,upperV13,eyesV13,lowerV13,upperV14,eyesV14,lowerV14");
   for(int f=0;f<97;f++){
    out.print(f);
    for(var p:videos){
     if(p.getInputStream().readNBytes(data,0,data.length)!=data.length)throw new IOException();
     int[] counts=new int[3];
     for(int i=0;i<data.length;i+=3){
      int y=i/432+60,r=data[i]&255,g=data[i+1]&255,b=data[i+2]&255;
      if(b>187&&b-g>65&&b-r>115)counts[y<104?0:y<125?1:2]++;
     }
     for(int n:counts)out.print(","+n);
    }
    out.println();
   }
  }
  for(var p:videos)if(p.waitFor()!=0)throw new IOException();
 }
}
