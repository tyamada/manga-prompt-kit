import java.io.*;
import java.util.*;
import java.nio.file.*;
class ArmCheck{ static Process video(String p)throws Exception{return new ProcessBuilder("ffmpeg","-v","error","-i",p,"-pix_fmt","rgb24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();}
 public static void main(String[]args)throws Exception{
 var rows=Files.readAllLines(Path.of(args[0],"joints.txt"));
 var clips=List.of(video("../mesh-v13/inspection.mp4"),video("inspection.mp4"));
 var pixels=new byte[1184*794*3];
 try(var log=new PrintWriter("arm.csv")){
 log.println("motion,frame,shoulderBlueV13,elbowBlueV13,palmBlueV13,shoulderBlueV14,elbowBlueV14,palmBlueV14");
 for(String line:rows){
 String[] item=line.split(" ");log.print(item[0]+","+item[1]);
 for(var clip:clips){
 if(clip.getInputStream().readNBytes(pixels,0,pixels.length)!=pixels.length)throw new IOException();
 for(int i=2;i<8;i+=2){
 int x=592+(int)Math.round(Double.parseDouble(item[i])),y=(int)Math.round(Double.parseDouble(item[i+1]));
 int n=0;
 int rad=i==6?42:34;
 for(int r=-rad;r<=rad;r++)for(int c=-rad;c<=rad;c++)if(r*r+c*c<=rad*rad && x+c>=592 && x+c<1184 && y+r>=0 && y+r<794){
 int j=((y+r)*1184+x+c)*3;
 int red=pixels[j]&255,green=pixels[j+1]&255,blue=pixels[j+2]&255;
 if(blue>187&&blue-green>65&&blue-red>115)n++;
 }
 log.print(","+n);
 }}
 log.println();
 }}
 for(var p:clips)if(p.waitFor()!=0)throw new Error();
 }}
