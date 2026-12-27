import java.io.*;
import java.util.Locale;
class Open49 extends Audit {
 static boolean ink(int c){return hair(c)&&g(c)<135;}
 public static void main(String[] args)throws Exception{
  try(var out=new PrintWriter("open49.csv")){
   out.println("time,guideOpen,v55Covered,v56Covered,newCovered,restored");
   for(int n=0;n<33;n++){
    String path=String.format("/f%03d.png",3*n);
    int[] a=Region40.pixels("full"+path),b=Region40.pixels("../turn-hair-imagegen-v55/composite"+path),c=Region40.pixels("composite"+path);
    boolean[] mark=new boolean[a.length];
    for(int step:new int[]{1,779,781}){
     for(int y=128;y<468;y++)for(int x=96;x<680;x++){
      int j=y*780+x;
      if(!ink(a[j])||ink(a[j+step]))continue;
      int span=2;
      while(span<=42&&!ink(a[j+span*step]))span++;
      if(span>42)continue;
      for(int p=1;p<span;p++){
       int k=j+p*step;
       if(g(a[k])>=200||skin(a[k])&&g(a[k])>=160)mark[k]=true;
      }
     }
    }
    int all=0,old=0,now=0,add=0,restore=0;
    for(int j=0;j<a.length;j++)if(mark[j]){
     all++;boolean u=ink(b[j]),v=ink(c[j]);
     if(u)old++;if(v)now++;if(!u&&v)add++;if(u&&!v)restore++;
    }
    out.printf(Locale.US,"%.2f,%d,%d,%d,%d,%d%n",n*.1,all,old,now,add,restore);
   }
  }
 }
}
