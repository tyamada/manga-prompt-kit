import java.io.*;
import java.util.*;
class Regions59 extends Tune59{
 public static void main(String[] args)throws Exception{
  String[] labels={"head","hairBelowHead","costume","other"};
  int[][] last=null;int[] prior=null;
  try(PrintWriter out=new PrintWriter("regions59.csv")){
   out.println("time,region,pixels,changed,v58RGB,v59RGB,transitionPixels,v58Transition,v59Transition");
   for(int i=0;i<33;i++){
    String f="/"+name(i)+".png";
    int[][] p={read("full"+f),read(base+"composite"+f),read("composite"+f)};
    int[] reg=new int[W*H];
    for(int j=0;j<reg.length;j++)reg[j]=j/W<445?0:j/W>=489?2:3;
    for(int k=2;k<=5;k++){
     String path="layers/"+parts[k]+f;
     int[] a=read(path),b=read(base+path);
     for(int j=445*W;j<reg.length;j++)if((a[j]|b[j])!=0)reg[j]=1;
    }
    long[][] s=new long[4][7];
    for(int j=0;j<reg.length;j++){
     int r=reg[j];s[r][0]++;if(p[1][j]!=p[2][j])s[r][1]++;
     int u=i>0&&(prior[j]==1||r==1)?1:r;
     if(i>0)s[u][4]++;
     for(int k=1;k<=2;k++)for(int c=0;c<=16;c+=8){
      int d=(p[k][j]>>c&255)-(p[0][j]>>c&255);
      s[r][k+1]+=Math.abs(d);
      if(i>0)s[u][k+4]+=Math.abs(d-((last[k][j]>>c&255)-(last[0][j]>>c&255)));
     }
    }
    for(int r=0;r<4;r++){
     long[] a=s[r];out.printf(Locale.US,"%.2f,%s,%d,%d,%.6f,%.6f,%d",i*.1,labels[r],a[0],a[1],a[2]/(3.*a[0]),a[3]/(3.*a[0]),a[4]);
     if(i>0)out.printf(Locale.US,",%.6f,%.6f%n",a[5]/(3.*a[4]),a[6]/(3.*a[4]));else out.println(",,");
    }
    last=p;prior=reg;
   }
  }
 }
}
