import java.io.*;
class Prior61 extends Tune61 {
 public static void main(String[] args)throws Exception{
  try(PrintWriter out=new PrintWriter("prior61.csv")){
   out.println("frame,layer,v60Changed,editedAgain");
   for(int i:new int[]{3,7,8,17,22})for(String layer:new String[]{"composite","bare","layers/back","layers/long"}){
    String f=layer+"/"+name(i)+".png";
    int[] a=read("../turn-hair-imagegen-v59/"+f),b=read(base+f),c=read(f);
    int n=0,m=0;
    for(int j=0;j<a.length;j++)if(a[j]!=b[j]){n++;if(b[j]!=c[j])m++;}
    out.printf("%d,%s,%d,%d%n",3*i,layer,n,m);
   }
  }
 }
}
