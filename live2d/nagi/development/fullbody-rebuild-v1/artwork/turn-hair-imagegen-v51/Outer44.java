import java.io.*;
class Outer44 {
 public static void main(String[] args)throws Exception{
  int[] ref=Region40.pixels("full/f069.png"),old=Region40.pixels("../turn-hair-imagegen-v50/composite/f069.png"),now=Region40.pixels("composite/f069.png");
  try(var out=new PrintWriter("right-gap.csv")){
   out.println("y,x0,x1,lightGuide,v50Dark,v51Dark,newDark");
   for(int y=160;y<394;y++){
    int prev=-1;
    for(int x=554;x<652;x++){
     int j=y*780+x;
     if(((ref[j]>>8)&255)>=135)continue;
     if(prev>=0&&x-prev>2&&x-prev<=42){
      int light=0,b=0,c=0,d=0;
      for(int k=y*780+prev+1;k<j;k++){
       if(((ref[k]>>8)&255)<200)continue;
       light++;
       boolean was=((old[k]>>8)&255)<135,is=((now[k]>>8)&255)<135;
       if(was)b++;
       if(is)c++;
       if(is&&!was)d++;
      }
      if(light>0)out.printf("%d,%d,%d,%d,%d,%d,%d%n",y,prev+1,x-1,light,b,c,d);
     }
     prev=x;
    }
   }
  }
 }
}
