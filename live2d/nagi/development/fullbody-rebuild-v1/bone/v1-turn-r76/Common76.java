import java.nio.file.*;
import java.io.*;
class Common76 extends Compare {
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));
 try(var f=new PrintWriter("common-jaw.csv")){
 f.println("k,commonColumns,mean75,mean76");
 for(int k=0;k<=192;k++){
 var art=read(Path.of("../v1-turn-r13/hair-art/"+rows.get(k+1).split(",")[1]+"-plain.png"));
 int[][] v=new int[2][];
 for(int i=0;i<2;i++)v[i]=read(Path.of(args[i],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(75+i)+"_"+k/2+".png"));
 int n=0,l=0,r=0;
 for(int x=310;x<470;x++){
 int a=jaw(art,x),b=jaw(v[0],x),c=jaw(v[1],x);
 if(a>0&&b>0&&c>0){n++;l+=Math.abs(a-b);r+=Math.abs(a-c);}
 }
 f.println(k+","+n+","+(n==0?",":l/(double)n+","+r/(double)n));
 }
 }
 }
}
