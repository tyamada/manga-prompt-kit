import java.io.*;
import java.util.*;
class EarCheck {
 static Process clip(String path)throws Exception {
    return new ProcessBuilder("ffmpeg","-v","error","-i",path,"-pix_fmt","rgb24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 }
 public static void main(String[] args)throws Exception{
   var pair=List.of(clip("../mesh-v12/inspection.mp4"),clip("inspection.mp4"));
   byte[] pixels=new byte[1184*794*3];
   try(var log=new PrintWriter("ear.csv")){
     log.println("turnFrame,earBlueV12,earBlueV13");
     for(int frame=-351;frame<160;frame++){
       if(frame>=0 && frame<97)log.print(frame);
       for(var p:pair){
         if(p.getInputStream().readNBytes(pixels,0,pixels.length)!=pixels.length)throw new IOException();
         if(frame<0||frame>=97)continue;
         int count=0,left=frame<48?324:236;
         for(int y=97;y<144;y++)for(int x=left;x<left+34;x++){
           int j=3*(1184*y+592+x);
           int r=pixels[j]&255,g=pixels[j+1]&255,b=pixels[j+2]&255;
           if(b>187&&b-g>65&&b-r>115)count++;
         }
         log.print(","+count);
       }
       if(frame>=0&&frame<97)log.println();
     }
   }
   for(var p:pair)if(p.waitFor()!=0)throw new IOException();
 }
}
