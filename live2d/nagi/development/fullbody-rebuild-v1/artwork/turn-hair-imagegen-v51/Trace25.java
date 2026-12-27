import java.io.File;
import javax.imageio.ImageIO;
class Trace25 {
 public static void main(String[] args)throws Exception{
  System.out.println("version,frame,brightDonorPixels,darkInBare,veryDarkInBare");
  for(int v:new int[]{50,51})for(int f:new int[]{0,3,6,9,12,15,18,21,24,27,30,36,39,48,51,54,57,60,63,81,90,93,96}){
   String path=String.format("/bare/f%03d.png",f);
   var donor=ImageIO.read(new File("../turn-hair-imagegen-v21"+path));
   var bare=ImageIO.read(new File("../turn-hair-imagegen-v"+v+path));
   int area=0,dark=0,deep=0;
   for(int y=480;y<590;y++)for(int x=105;x<231;x++){
    if((donor.getRGB(x,y)>>8&255)<232)continue;
    area++;
    int g=bare.getRGB(x,y)>>8&255;
    if(g<210)dark++;
    if(g<160)deep++;
   }
   System.out.printf("%d,%d,%d,%d,%d%n",v,f,area,dark,deep);
  }
 }
}
