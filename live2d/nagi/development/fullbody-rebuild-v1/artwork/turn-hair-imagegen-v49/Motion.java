import java.io.*;
class Motion extends Audit {
 public static void main(String[] args)throws Exception{
  try(var log=new PrintWriter("motion.csv")){
   log.println("start,end,v48_extra,v48_missing,v48_reverse,v49_extra,v49_missing,v49_reverse");
   Pic[] prev=null;
   for(int i=0;i<=32;i++){
    String name=String.format("f%03d.png",3*i);
    Pic[] p={new Pic("full/"+name,1),new Pic("../turn-hair-imagegen-v48/composite/"+name,1),new Pic("composite/"+name,1)};
    if(prev!=null){
     log.printf(java.util.Locale.US,"%.2f,%.2f",(i-1)*.1,i*.1);
     for(int k=1;k<=2;k++){
      int extra=0,missing=0,reverse=0;
      for(int j=0;j<N;j++){
       boolean a=p[0].m[j]!=prev[0].m[j],b=p[k].m[j]!=prev[k].m[j];
       if(a&&!b)missing++;
       if(!a&&b)extra++;
       if(a&&b&&p[0].m[j]!=p[k].m[j])reverse++;
      }
      log.printf(",%d,%d,%d",extra,missing,reverse);
     }
     log.println();
    }
    prev=p;
   }
  }
 }
}
