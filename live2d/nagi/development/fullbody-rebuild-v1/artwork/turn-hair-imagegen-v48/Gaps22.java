import java.io.File;
import javax.imageio.ImageIO;
class Gaps22 {
 public static void main(String[] args)throws Exception{
  System.out.println("frame,brightReference,newDarkHair,restoredLight,brightInBoth");
  for(int i:new int[]{6,12,24,27,30,48,60}){
   String f=String.format("f%03d.png",i);
   var src=ImageIO.read(new File("full/"+f));
   var old=ImageIO.read(new File("../turn-hair-imagegen-v47/composite/"+f));
   var now=ImageIO.read(new File("composite/"+f));
   int n=0,added=0,cleared=0,same=0;
   for(int y=0;y<src.getHeight();y++)for(int x=0;x<src.getWidth();x++){
    int c=src.getRGB(x,y);
    if((c>>8&255)<229||(c&255)<232)continue;
    n++;
    int p=old.getRGB(x,y),q=now.getRGB(x,y);
    boolean a=Audit.hair(p),b=Audit.hair(q);
    if(!a&&b)added++;
    if(a&&!b)cleared++;
    if((p>>8&255)>=229&&(q>>8&255)>=229)same++;
   }
   System.out.printf("%d,%d,%d,%d,%d%n",i,n,added,cleared,same);
  }
 }
}
