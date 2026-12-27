import java.io.*;
class Prior60 extends Tune60 {
 public static void main(String[] args)throws Exception{
  try(PrintWriter out=new PrintWriter("prior60.csv")){
   out.println("frame,layer,v59Changed,editedAgain");
   for(int i:new int[]{3,8,15,17})for(String layer:new String[]{"composite","bare","layers/back","layers/long"}){
    String f=layer+"/"+name(i)+".png";
    int[] a=read("../turn-hair-imagegen-v58/"+f),b=read(base+f),c=read(f);
    int n=0,m=0;
    for(int j=0;j<a.length;j++)if(a[j]!=b[j]){n++;if(b[j]!=c[j])m++;}
    out.printf("%d,%s,%d,%d%n",3*i,layer,n,m);
   }
  }
 }
}
