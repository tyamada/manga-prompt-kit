import javax.imageio.ImageIO;
import java.io.File;
import java.util.Locale;
class Spaces {
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.US);
  System.out.println("time,lightReference,v47Covered,v48Covered,newCovered,restored");
  for(int i:new int[]{2,4,8,9,10,16,20}){
   String f=String.format("f%03d.png",3*i);
   var a=ImageIO.read(new File("full/"+f));
   var b=ImageIO.read(new File("../turn-hair-imagegen-v47/composite/"+f));
   var c=ImageIO.read(new File("composite/"+f));
   int light=0,old=0,now=0,added=0,cleared=0;
   for(int y=805;y<a.getHeight();y++)for(int x=165;x<629;x++){
    if(x>=236&&x<530)continue;
    int ref=a.getRGB(x,y);
    if((ref>>8&255)<229||(ref&255)<232)continue;
    light++;
    boolean prev=Audit.hair(b.getRGB(x,y)),cur=Audit.hair(c.getRGB(x,y));
    if(prev)old++;if(cur)now++;if(cur&&!prev)added++;if(prev&&!cur)cleared++;
   }
   System.out.printf("%.2f,%d,%d,%d,%d,%d%n",i*.1,light,old,now,added,cleared);
  }
 }
}
