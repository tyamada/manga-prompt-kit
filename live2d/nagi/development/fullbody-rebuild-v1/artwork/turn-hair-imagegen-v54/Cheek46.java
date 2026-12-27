import java.io.PrintWriter;
import java.util.Locale;
class Cheek46 extends Audit {
 public static void main(String[] args)throws Exception{
  try(var out=new PrintWriter("cheek-boundary.csv")){
   out.println("time,side,v53MaskError,v54MaskError,v53OverSkin,v54OverSkin,v53Missing,v54Missing,v53RGB,v54RGB");
   for(int n=0;n<=32;n++){
    String name=String.format("/f%03d.png",n*3);
    Pic a=new Pic("full"+name,1);
    Pic[] p={new Pic("../turn-hair-imagegen-v53/composite"+name,1),new Pic("composite"+name,1)};
    for(int side=0;side<2;side++){
     int left=side==0?120:269;
     int[][] d=new int[4][2];
     for(int y=173;y<243;y++)for(int x=left;x<left+73;x++){
      int j=y*W+x,c=a.a[j];
      for(int k=0;k<2;k++){
       int v=p[k].a[j];
       if(a.m[j]!=p[k].m[j])d[0][k]++;
       if(p[k].m[j]&&skin(c))d[1][k]++;
       if(a.m[j]&&skin(v))d[2][k]++;
       d[3][k]+=Math.abs(r(c)-r(v))+Math.abs(g(c)-g(v))+Math.abs(b(c)-b(v));
      }
     }
     out.printf(Locale.US,"%.2f,%s",n*.1,side==0?"left":"right");
     for(int m=0;m<3;m++)out.printf(",%d,%d",d[m][0],d[m][1]);
     out.printf(Locale.US,",%.4f,%.4f%n",d[3][0]/15330.,d[3][1]/15330.);
    }
   }
  }
 }
}
