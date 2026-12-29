package fresh;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import static java.lang.Math.*;
class Steps extends Fringe {
 public static void main(String[] args)throws Exception{
 Locale.setDefault(Locale.ROOT);
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));var f=d.resolve("fringe");
 int n=0,last=0;Shape[] prev=new Shape[3];
 try(var out=new PrintWriter(f.resolve("intervals.csv").toFile())){
 out.println("start,end,region,artTravel,travel47,travel48,err47,err48");
 for(int t=0;t<=96;t++){
 var r=rows.get(t+1).split(",");if(!r[3].equals("0"))continue;
 Shape[] cur={new Shape(read(d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile())),new Shape(frame(47,t*2)),new Shape(frame(48,t*2))};
 if(n>0){
 double[][] motion=new double[3][5];
 for(int i=0;i<3;i++){
 var p=distance(prev[i],cur[i],marks[n-1],0,0);var q=distance(cur[i],prev[i],marks[n],0,0);
 for(int j=0;j<5;j++)motion[i][j]=(p[j]+q[j])/2;
 }
 for(int j=0;j<5;j++){double a=motion[0][j],b=motion[1][j],c=motion[2][j];
 out.printf("%d,%d,%s,%.4f,%.4f,%.4f,%.4f,%.4f%n",last,t,names[j],a,b,c,abs(a-b),abs(a-c));}
 }
 last=t;n++;prev=cur;
 }
 }
 }
}
