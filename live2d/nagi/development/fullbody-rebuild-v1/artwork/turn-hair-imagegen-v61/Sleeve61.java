import java.io.*;
class Sleeve61 extends Tune61{
 public static void main(String[] args)throws Exception{
  try(PrintWriter out=new PrintWriter("sleeve61.csv")){
   out.println("y,v60Edge,v61Edge,v60DarkRuns,v61DarkRuns,v60MinGreen,v61MinGreen");
   int[][] b={read(base+"bare/f042.png"),read("bare/f042.png")};
   for(int y=608;y<H;y++){
    int[] g={255,255},runs={0,0},edge={0,0};
    for(int i=0;i<2;i++){
     boolean prev=false;
     for(int x=y>=800?665:648;x<722;x++){
      int v=Audit.g(b[i][y*W+x]);
      if(v<g[i]){edge[i]=x;g[i]=v;}
      if(!prev&&v<145)runs[i]++;
      prev=v<145;
     }
    }
    out.printf("%d,%d,%d,%d,%d,%d,%d%n",y,edge[0],edge[1],runs[0],runs[1],g[0],g[1]);
   }
  }
 }
}
