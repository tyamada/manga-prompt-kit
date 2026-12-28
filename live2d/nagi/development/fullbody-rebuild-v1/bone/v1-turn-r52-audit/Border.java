package fresh;
import java.util.*;
import java.io.*;
import javax.imageio.*;
import java.awt.image.*;
import java.nio.file.*;
import static java.lang.Math.*;
class Border extends Baseline {
 static int red(int c){return c>>16&255;}
 static double cross(int[] p,int j,int d){
 if(red(p[j])>=140||red(p[j+d])<140)return Double.NaN;
 boolean h=false,s=false;
 for(int i=0;i<4;i++){h|=hair(p[j-i*d]);s|=skin(p[j+d*(1+i)]);}
 if(!h||!s)return Double.NaN;
 return (140.-red(p[j]))/(red(p[j+d])-red(p[j]));
 }
 static double near(int[] p,int j,int d,int limit){
 for(int i=0;i<=limit;i++)for(int b:new int[]{i,-i}){
 double t=cross(p,j+b*d,d);if(Double.isFinite(t))return b+t;}
 return Double.NaN;
 }
 static int[][] boxes={{207,137,575,256},{193,296,357,406},{423,296,588,406}};
 static String[] labels={"forehead","leftCheek","rightCheek"};
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var out=dir.resolve("../v1-turn-r52-audit");var rows=Files.readAllLines(dir.resolve("overall.csv"));
 int[] prev=null;
 try(var o=new PrintWriter(out.resolve("boundary.csv").toFile())){
 o.println("half,ref,offset,region,source,n,roughSum,kinks,peak,x,y,matched,offsetSum,steps,stepSum");
 for(int k=0;k<=192;k++){
 var row=rows.get(k+1).split(",");var li=read(new File(file(k).replace("mid51","mid52")));var ar=read(dir.resolve("../v1-turn-r13/hair-art/"+row[1]+"-plain.png").toFile());
 for(int i=0;i<3;i++)for(int v=0;v<2;v++){
 var p=v==0?ar:li;var b=boxes[i];int n=0,c=0,x0=0,y0=0,m=0,l=0;double sum=0,peak=0,e=0,move=0;
 for(int y=b[1];y<b[3];y++)for(int x=b[0];x<b[2];x++){
 int j=y*W+x;
 for(int d:new int[]{1,-1,W,-W}){
 double t=cross(p,j,d);if(!Double.isFinite(t))continue;
 int axis=abs(d)==1?W:1;
 double a=near(p,j-axis*3,d,4),h=near(p,j+axis*3,d,4);
 if(!Double.isFinite(a+h)||abs(a-h)>6.5)continue;
 double r=abs(t-(a+h)*.5);n++;sum+=r;if(r>=1)c++;
 if(r>peak){peak=r;x0=x;y0=y;}
 double g=near(v==0?li:ar,j,d,20);if(Double.isFinite(g)){e+=abs(g-t);m++;}
 if(v==1&&prev!=null){g=near(prev,j,d,12);if(Double.isFinite(g)){move+=abs(g-t);l++;}}
 }}
 o.println(k+","+row[1]+","+row[2]+","+labels[i]+","+v+","+n+","+sum+","+c+","+peak+","+x0+","+y0+","+m+","+e+","+l+","+move);
 }
 prev=li;
 }
 }}
}
