import java.io.*;
class Rim44 {
 public static void main(String[] args)throws Exception{
  int[] src=Region40.pixels("full/f069.png"),old=Region40.pixels("../turn-hair-imagegen-v51/composite/f069.png"),now=Region40.pixels("composite/f069.png");
  try(var out=new PrintWriter("rim.csv")){
   out.println("y,guideX,v51X,v52X,v51Abs,v52Abs,v51Bright,v52Bright");
   for(int y=319;y<434;y++){
    int[] edge=new int[3],bright=new int[3];int k=0;
    for(int[] p:new int[][]{src,old,now}){
     int x=557;
     while(x>479&&((p[y*780+x-1]>>8)&255)<135)x--;
     edge[k]=x;
     for(int u=edge[0]-12;u<edge[0]+6;u++)if(((p[y*780+u]>>8)&255)>228&&((src[y*780+u]>>8)&255)<220)bright[k]++;
     k++;
    }
    out.printf("%d,%d,%d,%d,%d,%d,%d,%d%n",y,edge[0],edge[1],edge[2],Math.abs(edge[1]-edge[0]),Math.abs(edge[2]-edge[0]),bright[1],bright[2]);
   }
  }
 }
}
