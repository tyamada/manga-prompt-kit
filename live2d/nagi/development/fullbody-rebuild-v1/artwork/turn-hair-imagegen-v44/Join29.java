import java.io.File;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.PrintWriter;
class Join29 {
 static BufferedImage load(int v,String layer,int f)throws Exception{
  return ImageIO.read(new File(String.format("../turn-hair-imagegen-v%d/%s/f%03d.png",v,layer,f)));
 }
 static int g(BufferedImage p,int x,int y){return (p.getRGB(x,y)>>8)&255;}
 public static void main(String[] args)throws Exception{
  try(var out=new PrintWriter("points.csv")){
   out.println("frame,x,y,guideGreen,v28Green,v44Green,owner,compositeRGBMatchesGuide");
   System.out.println("frame,candidates,shirt,rear,unmatched,oldMissingRows,newMissingRows,oldMismatch,newMismatch");
   for(int f:new int[]{27,57,63}){
    var old=load(28,"bare",f);var p=load(31,"bare",f);var ref=load(31,"full",f);var rear=load(31,"layers/back",f);
    var donor=load(21,"bare",f);var prev=load(28,"composite",f);var now=load(31,"composite",f);
    int n=0,b=0,miss=0,m0=0,m1=0,e0=0,e1=0;
    for(int y=574;y<600;y++){
     int a0=255,a1=255;
     for(int x=111;x<177;x++){
      a0=Math.min(a0,g(old,x,y));a1=Math.min(a1,g(p,x,y));
      boolean ok=now.getRGB(x,y)==ref.getRGB(x,y);
      if(!ok)e1++;
      if(prev.getRGB(x,y)!=ref.getRGB(x,y))e0++;
      if(y>=590||g(donor,x,y)<232||g(old,x,y)>=210)continue;
      n++;boolean cover=(rear.getRGB(x,y)>>>24)!=0;
      if(cover)b++;
      if(!ok)miss++;
      out.printf("%d,%d,%d,%d,%d,%d,%s,%b%n",f,x,y,g(ref,x,y),g(old,x,y),g(p,x,y),cover?"rear":"shirt",ok);
     }
     if(a0>=160)m0++;
     if(a1>=160)m1++;
    }
    System.out.printf("%d,%d,%d,%d,%d,%d,%d,%d,%d%n",f,n,n-b,b,miss,m0,m1,e0,e1);
   }
  }
 }
}
