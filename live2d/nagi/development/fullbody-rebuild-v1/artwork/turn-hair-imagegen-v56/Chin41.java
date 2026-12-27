import java.io.*;
import java.util.*;
class Chin41 {
 // Lower jaw, 3.00 s. Sample the darkest point in each column.
 public static void main(String[] args)throws Exception{
  try(var out=new PrintWriter("chin-profile.csv")){
   out.println("x,guideY,v55Y,v56Y");
   int[][] a={Region40.pixels("full/f090.png"),Region40.pixels("../turn-hair-imagegen-v55/composite/f090.png"),Region40.pixels("composite/f090.png")};
   for(int x=360;x<=443;x++){
    out.print(x);
    for(int[] p:a){
     int y0=0,min=256;
     for(int y=401;y<453;y++){
      int g=(p[y*780+x]>>8)&255;
      if(g<min){min=g;y0=y;}
     }
     out.print(","+y0);
    }
    out.println();
   }
  }
 }
}
