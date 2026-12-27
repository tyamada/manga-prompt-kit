import javax.imageio.ImageIO;
import java.io.*;
class Jaw {
 public static void main(String[] args)throws Exception{
 try(var log=new PrintWriter("jaw.csv")){
 log.println("frame,v36_bright,v37_bright");
 for(int n:new int[]{69,72,75}){
 String f=String.format("f%03d.png",n);
 var a=ImageIO.read(new File("full/"+f));
 log.print(n);
 for(String p:new String[]{"../turn-hair-imagegen-v36/",""}){
 var b=ImageIO.read(new File(p+"composite/"+f));
 int count=0;
 for(int y=427;y<465;y++)for(int x=447;x<516;x++){
 int c=b.getRGB(x,y);
 if(((c>>8)&255)>=220&&(c&255)>=225&&((a.getRGB(x,y)>>8)&255)<210)count++;
 }
 log.print(","+count);
 }
 log.println();
 }
 }
 }
}
