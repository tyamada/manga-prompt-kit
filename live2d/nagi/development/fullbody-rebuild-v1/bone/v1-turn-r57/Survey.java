import java.io.*;
import java.util.*;
import javax.imageio.ImageIO;
class Survey {
 static final int w=780,h=1344,n=w*h;
 static int[] queue=new int[n],seen=new int[n];static int epoch;
 static int[] sample(int[] p,int threshold,String id,PrintWriter detail){
  int[] count=new int[6]; epoch++;
  for(int i=0;i<n;i++){
   if(p[i]>>>24<threshold)continue;
   count[0]++;
   int r=p[i]>>16&255,g=p[i]>>8&255,b=p[i]&255;
   if(r>146&&r>b+8){count[4]++;if(r>=165&&r>g+5&&g>b&&b>=75&&r>b+15)count[5]++;}
   if(seen[i]==epoch)continue;
   int m=1;queue[0]=i;seen[i]=epoch;
   for(int j=0;j<m;j++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
    int z=queue[j]+y*w+x;
    if(z>=0&&z<n&&seen[z]!=epoch&&(p[z]>>>24)>=threshold){queue[m++]=z;seen[z]=epoch;}
   }
   if(m==1)count[1]++;if(m<=8){count[2]++;count[3]+=m;
    detail.println(id+","+threshold+","+(i%w)+","+(i/w)+","+m);}
  }
  return count;
 }
 public static void main(String[] a)throws Exception{
  var dir=new File(a[0]);
  try(var out=new PrintWriter(new File(dir,"frames.csv"));var pts=new PrintWriter(new File(dir,"small.csv"))){
   out.println("group,k,seconds,area,single,smallGroups,smallPx,warm,skin,area16,single16,smallGroups16,smallPx16,warm16,skin16,xorPrev,oneSamplePxPrev");
   pts.println("group,k,threshold,x,y,area");
   for(String group:new String[]{"bang57","short57","long57"}){
    int[] last=null,before=null;
    for(int k=0;k<=192;k++){
     int[] p=ImageIO.read(new File(group+k+".png")).getRGB(0,0,w,h,null,0,w);
     var id=group+","+k;out.printf(Locale.ROOT,"%s,%.4f",id,k/60.);
     for(int threshold:new int[]{128,16})for(int v:sample(p,threshold,id,pts))out.print(","+v);
     int delta=0,blink=0;
     if(last!=null)for(int i=0;i<n;i++)if((p[i]^last[i])<0){delta++;if(before!=null&&(before[i]^last[i])<0)blink++;}
     out.println(","+delta+","+blink);out.flush();before=last;last=p;
    }
   }
  }
 }
}
