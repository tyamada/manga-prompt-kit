package fresh;
import java.io.*;
import java.awt.image.*;
class Lower extends Compare{
 public static void main(String[] args)throws Exception{
  try(var log=new PrintWriter("lower.csv")){
   log.println("frame,outerBackground,centerRibbon,other,nearThreshold");
   int[] prev=null;
   for(int i=0;i<=96;i++){
    var im=read(args[0]+"/ZoomHair"+(398+i)+".png");
    int[] b=flat(im,new BufferedImage(W,H,1));int[] n=new int[4];
    if(prev!=null){
     for(int j=489*W;j<N;j++){
      if(hair(b[j])==hair(prev[j]))continue;
      int x=j%W,y=j/W;
      int c=hair(b[j])?prev[j]:b[j];
      n[(c>>8&255)>230&&((c>>16)&255)>225?0:x>=294&&x<=490&&y>=535&&y<=722?1:2]++;
      if(Math.abs((b[j]>>8&255)-(prev[j]>>8&255))<10)n[3]++;
     }
     log.printf("%d,%d,%d,%d,%d%n",i,n[0],n[1],n[2],n[3]);
    }prev=b;
   }
  }
 }
}
