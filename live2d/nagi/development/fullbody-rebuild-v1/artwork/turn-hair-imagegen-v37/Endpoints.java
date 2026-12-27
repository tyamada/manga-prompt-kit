import java.io.PrintWriter;
import java.util.Locale;
class Endpoints extends Fine {
 public static void main(String[] args)throws Exception{
  try(var out=new PrintWriter("endpoints.csv")){
   out.println("start,end,version,startOnly,endOnly,both,opposite");
   boolean[][] last=null;
   for(int i=0;i<=32;i++){
    String name=String.format("f%03d.png",i*3);
    boolean[][] p={small(new Pic("full/"+name,1)),small(new Pic("../turn-hair-imagegen-v36/composite/"+name,1)),small(new Pic("composite/"+name,1))};
    if(last!=null)for(int k=1;k<=2;k++){
     int a=0,b=0,c=0,d=0;
     for(int j=0;j<N;j++){
      boolean prev=last[0][j]!=last[k][j], next=p[0][j]!=p[k][j];
      if(prev&&next){c++;if(last[0][j]!=p[0][j])d++;}
      else if(prev)a++;
      else if(next)b++;
     }
     out.printf(Locale.US,"%.2f,%.2f,%d,%d,%d,%d,%d%n",(i-1)*.1,i*.1,35+k,a,b,c,d);
    }
    last=p;
   }
  }
 }
}
