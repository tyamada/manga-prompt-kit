import java.io.*;
import java.util.*;
class Check55 extends Tune55{
 public static void main(String[] args)throws Exception{
  try(PrintWriter out=new PrintWriter("recompose55.csv")){
   out.println("seconds,stackMismatch,soloMismatch,differentFromGuide,v54DifferentFromGuide,changedPixels,RGB,v54RGB");
   for(int i=0;i<33;i++){
    String f="/"+name(i)+".png";
    int[][] p=new int[6][];
    int bad=0;
    for(int k=0;k<6;k++){
     p[k]=read((k>1?"layers/":"")+parts[k]+f);
     if(k>=2){
      int[] solo=read(parts[k]+f);
      for(int j=0;j<solo.length;j++){
       int c=p[k][j];if(c!=0&&(c>>>24)!=255)throw new AssertionError("alpha");
       if(solo[j]!=(c==0?p[1][j]:c))bad++;
      }
     }
    }
    int[] now=merge(p),stored=read("composite"+f),old=read(base+"composite"+f);
    int gap=0,a=0,b=0,d=0;long e=0,g=0;
    for(int j=0;j<now.length;j++){
     if(now[j]!=stored[j])gap++;
     if(now[j]!=p[0][j])a++;
     if(old[j]!=p[0][j])b++;
     if(old[j]!=now[j])d++;
     for(int m=0;m<=16;m+=8){
      int ref=p[0][j]>>m&255;
      e+=Math.abs((now[j]>>m&255)-ref);
      g+=Math.abs((old[j]>>m&255)-ref);
     }
    }
    out.printf(Locale.US,"%.2f,%d,%d,%d,%d,%d,%.5f,%.5f%n",i*.1,gap,bad,a,b,d,e/(3.*now.length),g/(3.*now.length));
    if(gap+bad>0)throw new AssertionError(f);
   }
  }
 }
}
