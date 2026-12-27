import java.io.*;
class Tips60 extends Tune60 {
 public static void main(String[] args)throws Exception {
  try(PrintWriter out=new PrintWriter("tips60.csv")){
   out.println("seconds,region,guideDark,v59Dark,v60Dark,v59Different,v60Different,v59ChangeError,v60ChangeError");
   for(int z=0;z<2;z++){
    int[][] prior=null;
    for(int i=16;i<=18;i++){
     String f="/"+name(i)+".png";
     int[][] a={read("full"+f),read(base+"composite"+f),read("composite"+f)};
     int[] s=new int[7];
     for(int y=z==0?800:860;y<(z==0?860:906);y++)for(int x=z==0?292:273;x<(z==0?327:317);x++){
      int j=y*W+x;
      for(int k=0;k<3;k++){
       boolean dark=Audit.hair(a[k][j]);
       if(dark)s[k]++;
       if(k==0)continue;
       if(dark!=Audit.hair(a[0][j]))s[k+2]++;
       if(prior!=null&&((dark!=Audit.hair(prior[k][j]))!=(Audit.hair(a[0][j])!=Audit.hair(prior[0][j]))))s[k+4]++;
      }
     }
     out.printf(java.util.Locale.US,"%.2f,%s,%d,%d,%d,%d,%d,%s,%s%n",i*.1,z==0?"fine":"wide",s[0],s[1],s[2],s[3],s[4],prior==null?"":s[5],prior==null?"":s[6]);
     prior=a;
    }
   }
  }
 }
}
