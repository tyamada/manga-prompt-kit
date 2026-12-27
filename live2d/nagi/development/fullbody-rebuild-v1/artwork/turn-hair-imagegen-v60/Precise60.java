import java.io.*;
import java.util.*;
class Precise60 extends Audit {
 static boolean[] small(Pic p){
  boolean[] m=new boolean[N];
  for(int j=0;j<N;j++){
   int c=p.a[j];m[j]=hair(c)&&(j/W<275||r(c)<149&&g(c)<135);
  }
  components(m,p.a,12);return m;
 }
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.US);
  try(var out=new PrintWriter("precise60.csv")){
   out.println("seconds,v59_diff,v60_diff,guide_change,v59_change,v60_change,v59_extra,v60_extra,v59_missing,v60_missing");
   boolean[][] prev=null;
   for(int i=0;i<33;i++){
    String f=String.format("f%03d.png",3*i);
    boolean[][] p={small(new Pic("full/"+f,1)),small(new Pic("../turn-hair-imagegen-v59/composite/"+f,1)),small(new Pic("composite/"+f,1))};
    out.printf("%.2f,%.9f,%.9f",i*.1,diff(p[0],p[1],0,H),diff(p[0],p[2],0,H));
    if(i==0)out.print(",,,,,,,");
    else{
     for(int k=0;k<3;k++)out.printf(",%.9f",diff(prev[k],p[k],0,H));
     for(boolean ref:new boolean[]{false,true})for(int k=1;k<=2;k++){
      int count=0;
      for(int j=0;j<N;j++)if((prev[0][j]!=p[0][j])==ref&&(prev[k][j]!=p[k][j])!=ref)count++;
      out.print(","+count);
     }
    }
    out.println();prev=p;
   }
  }
 }
}
